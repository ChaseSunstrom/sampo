---
id: T-8272
type: FEATURE
tier: L
status: planned
priority: normal
scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_exec_vectors.py, plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/objections.py, plugin/tests/test_objections.py, plugin/lib/sampo/draft.py, docs/map/files-lib-8.md, docs/map/ops-1.md]
depends_on: []
source: discovered
created: 2026-11-29T23:24:59Z
updated: 2026-12-03T15:01:56Z
asked: derived
batch: [T-3564, T-7029, T-7826, T-7827]
inferred_deps: [T-3538]
inferred_why: T-3538: named in its request
planned_by: run-plan
rival_at: 2026-12-01T05:33:40Z
rival_split: true
lane_branch: foreman/T-8272
base: 446fd5b371f12f950ee72a1c2d7e194ae6ee0386
base_tree: 96d0297086dae2a08596f22883cba3bc1f8cfde0
lane_born: 2026-12-02T23:37:18Z
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-12-02T23:37:22Z
plan0_scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_exec_vectors.py, plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/objections.py, plugin/tests/test_objections.py]
builder_model: haiku
review_tree: 88517c633bf1
changes_asked: a082132fa3a9b66ec
changes_asked_at: 2026-12-02T23:54:05Z
changes_asked_tree: 11402ad311ef
paused_tree: 0918358651e49ad1836116fd274076bd7da754f6
run_kept: ~/.claude/foreman.lanes/T-8272
---
# Batch: SECURITY guard (prove first): _HEREDOC_…; Spawn:fm-builder row is written when th…; classify_spawn: a failed sec…
## Raw request
> T-3564: SECURITY guard (prove first): _HEREDOC_START (fmguard.py ~759) has no boundary after the closing quote, so <<"E"OF is read as delimiter E while bash ends the body at EOF; commands after the real end may be hidden from the guard. sampo prove with a FORMS row (a write after the heredoc must still be refused), then fix the delimiter parse to bash's word rules (T-3538 security review)
> T-7029: spawn:fm-builder row is written when the argv is built (serve._claude_cmd), so a launch whose Popen fails (claude missing) still counts as a spawn; move the write after Popen at serve.py session and run sites (T-5838 review, MEDIUM)
> (a follow-up captured on T-5838)
> T-7826: classify_spawn: a failed second claim write after Popen removes the claim while the classifier still runs, so a parallel brief may start a second classifier (extra model calls, no wrong rows) (from T-5723's audit)
> T-7827: objections._class_of still keyword-labels findings for the 'sampo audit ahead' class rows, the same keyword table T-5723 replaced for the builder brief (from T-5723's audit)
## Interpretation
Four members, each a small defect with its own test, in one batch because each lands in a module its own tests cover. Ordering: T-3564 first, since it is the security item (the guard can miss a command after a heredoc's real end); its prove step is a hard gate. Reading 1 (chosen): T-3564 red first on the FORMS corpus; if the <<"E"OF bypass does not reproduce on trunk, stop and report, and change nothing in fmguard. The regex at plugin/lib/fmguard.py:2598 (_HEREDOC_START) reads <<"E"OF as delimiter E: its quote group closes after E and nothing requires a boundary before OF, while bash reads the word EOF. The ticket's ~759 and the plan's 2592 are stale; the line is 2598. T-7029: serve.py:1609 writes sbudget.record('spawn:fm-builder') inside _spawn_model, which _claude_cmd (1619) calls to build argv before the Popen at serve.py:2176 (session) and 3044 (run), so a failed Popen still counts. T-7826: lanes.py:5543 classify_spawn writes a claim, starts the child, then writes a second claim; a failure of that second write drops the claim while the child runs. T-7827: objections.py:18 _class_of picks the first DEFECT_CLASSES keyword, the table T-5723 replaced for the builder brief (lanes.py:5395: classes are asked of the local model per finding, via _classify_text at lanes.py:5458). Reading 2 (ruled out): T-3564 as prove-only, or the other three deferred; ruled out because the raw request says 'then fix' for T-3564 and the other three are members of this batch.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3564: a heredoc whose closing quote is followed by more word characters (<<"E"OF) takes its body to EOF as bash does, and a write after the real end is still refused — verify with `python3 plugin/tests/run.py -k heredoc_delimiter_forms test_guard_exec_vectors`
- [ ] T-7029: a failed spawn writes no spawn:fm-builder budget record, and a started child writes exactly one — verify with `python3 plugin/tests/run.py -k spawn_record_after_popen test_serve`
- [ ] T-7826: a classify_spawn whose second claim write fails after Popen keeps its claim while the child runs, and exactly one classifier child starts — verify with `python3 plugin/tests/run.py -k classify_spawn_keeps_claim test_lanes`
- [ ] T-7827: a finding is classed by the T-5723 classifier (lanes._classify_text), not by the keyword table, and the sampo audit ahead tests pass with it — verify with `python3 plugin/tests/run.py -k class_of_routed test_objections`
## Non-goals
## Approach (options → choice → why)
1. use what exists: four targeted fixes in the modules that own each defect, each red first in the module that owns it (test_guard_exec_vectors.py, test_serve.py, test_lanes.py, test_objections.py); the delimiter fix replaces the regex group with a bash-word scanner after << or <<- (it reads runs of unquoted characters, single-quoted, double-quoted and backslash-escaped text, stops at an unquoted metacharacter, strips the quotes, and marks the word quoted when any quoting appeared), and the existing count check at fmguard.py:4940, 5721 and 7205 stays as the fail-closed backstop for any form the scanner does not read; the record move goes after each Popen; the claim is kept when the second write fails after Popen and released only when Popen itself fails; _class_of routes through lanes._classify_text with its cache, so the keyword table is no longer the class source. fails if: the scanner rejects a plain quoted delimiter that bash accepts, which over-refuses; then the positive control in the FORMS row fails and the scanner is narrowed. likely outcome: the bypass row goes green and the benign row stays allowed. 2. one shared helper in lanes.py and serve.py for the claim and the budget record; fails if: the claim and the budget record have different lifetimes, so the helper hides the ordering bug instead of fixing it; likely outcome: a six-file change for two one-line moves. 3. a regex that repeats the delimiter group with quote stripping after the match; fails if: it mishandles backslash escapes and $'...' quoting, which the scanner reads whole; likely outcome: a new bypass shape with the same root cause. 4. do less: ship T-3564 only (the security item, with its prove step as the hard gate) and defer T-7029, T-7826 and T-7827; fails if: the spawn budget keeps counting failed launches and the classifier keeps its keyword labels, which the reviews flagged; likely outcome: one security fix and one test module. Choice 1 (60%): the four defects are separate code paths with separate tests, and the scanner is the only option that reads bash's word rules; 60% because the regex, line and call-site facts were read, but no red run was made in planning.
## Risks and rollback
The T-3564 scanner must not over-refuse: the benign FORMS row (a plain quoted delimiter followed by a safe command) stays allowed, and an unclosed quote fails closed through the count check. The serve.py move must keep the record for a child that starts and then fails; a record after a successful Popen still counts the spawn, so both branches are tested. T-7029 and T-7826 land together, because moving the record after Popen opens the window where a child runs with no row if the write then fails. classify_spawn keeps the claim only while the child runs and releases it when Popen fails; the test forces the second write to fail and asserts exactly one classifier child starts, so no second classifier runs. T-7827 calls the local model once per finding in audit ahead, so the test stubs lanes._classify_text and the cost is checked against the audit's budget; archived findings are classified on read and never rewritten. Rollback: revert each member's commit separately (the scanner, the record move, the claim, the class route).
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py; past FIXes T-10000, T-3538, T-5906, T-5907, T-6332.
## Execution prompt
## Steps
1. [ ] T-3564 (red first, the security item): in plugin/tests/test_guard_exec_vectors.py class ExecVectors add heredoc_delimiter_forms as FORMS rows, each followed by a refused write: <<"E"OF, <<E"OF", <<'E'O"F", <<\EOF and <<-"E"OF; add one benign row with a plain quoted delimiter that must stay allowed; run its -k line and confirm the <<"E"OF row is red on trunk. If it is green on trunk, stop: report that the bypass does not reproduce and change nothing in fmguard.py
2. [x] T-3564 fix: replace the delimiter group of _HEREDOC_START (plugin/lib/fmguard.py:2598) with the bash-word scanner after << and <<-, used by _drop_data_heredocs (fmguard.py:3046) too; keep the count checks at fmguard.py:4940, 5721 and 7205 as the backstop; re-run the step-1 -k line: every form and the control pass
3. [x] T-7029 and T-7826 (red first): in plugin/tests/test_serve.py add spawn_record_after_popen (a Popen that raises leaves no spawn:fm-builder record; a started child leaves one); in plugin/tests/test_lanes.py add classify_spawn_keeps_claim (a second claim write that raises after Popen keeps the claim and exactly one classifier child starts; a failed Popen releases the claim); run both -k lines and confirm each is red on trunk
4. [x] T-7029 and T-7826 fix, landed together: in plugin/lib/sampo/serve.py move sbudget.record('spawn:fm-builder') out of _spawn_model (line 1609) to after the Popen at the session site (line 2176) and the run site (line 3044); in plugin/lib/sampo/lanes.py classify_spawn (line 5543) keep the claim when the second write fails after Popen and release it only when Popen itself fails; re-run both step-3 -k lines
5. [x] T-7827 (red first, then fix): in plugin/tests/test_objections.py class Objections add class_of_routed: a finding whose text carries a keyword only inside a longer word is classed by a stubbed lanes._classify_text, and _class_of calls it; run the -k line and confirm red. Then change objections.py _class_of (line 18) to route through lanes._classify_text with its cache, keeping the keyword table only as the fallback when the classifier returns nothing; update the 'sampo audit ahead' tests (test_objections.py, around line 115) in the same change; re-run the -k line and the test_objections module
6. [ ] Run the full gates and the review once at close (not per step)  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py -k heredoc_delimiter_forms test_guard_exec_vectors 2>&1 | tail -60` → ✗ exit 1 · Ran 1 tests in 10.2s (1 jobs, 14 at a time; slowest: Review 0s; cpu 5.8 s) / FAILED (1 classes: test_guard_exec_vectors.Review) [ran] [tree 11f700f42715] [world c30dcdb9a4] (2026-12-02T23:38:20Z)
- (step 1) `python3 plugin/tests/run.py -k heredoc_delimiter_forms test_guard_exec_vectors` → ✗ exit 1 · Ran 1 tests in 4.5s (1 jobs, 14 at a time; slowest: Review 0s; cpu 1.3 s) / FAILED (1 classes: test_guard_exec_vectors.Review) [ran] [tree 11f700f42715] [world c30dcdb9a4] (2026-12-02T23:38:29Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py -k heredoc_delimiter_forms test_guard_exec_vectors 2>&1 | tail -25` → exit 0 · Ran 1 tests in 8.1s (1 jobs, 14 at a time; slowest: Review 0s; cpu 1.4 s; waited 6 s of 8 s wall for a slot (77%), 6 s summed over jobs) / OK [ran] [tree 915fe79e1a3d] [world c30dcdb9a4] (2026-12-02T23:40:34Z)
- (step 2) `python3 plugin/tests/run.py -k heredoc_delimiter_forms test_guard_exec_vectors` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 14 at a time; slowest: Review 0s; cpu 1.3 s) / OK [ran] [tree 915fe79e1a3d] [world c30dcdb9a4] (2026-12-02T23:40:40Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py -k spawn_record_after_popen test_serve 2>&1 | tail -30` → ✗ exit 1 · Ran 2 tests in 8.2s (1 jobs, 14 at a time; slowest: SpawnRowAfterPopen 6s; cpu 3.9 s) / FAILED (1 classes: test_serve.SpawnRowAfterPopen) [ran] [tree 663fac2ec203] [world c30dcdb9a4] (2026-12-02T23:45:14Z)
- (step 3) `python3 plugin/tests/run.py -k spawn_record_after_popen test_serve` → exit 0 · Ran 2 tests in 6.7s (1 jobs, 14 at a time; slowest: SpawnRowAfterPopen 5s; cpu 3.8 s) / OK [ran] [tree d7854fc5c1d8] [world c30dcdb9a4] (2026-12-02T23:46:08Z)
- (step 3) `python3 plugin/tests/run.py -k classify_spawn_keeps_claim test_lanes` → exit 0 · Ran 2 tests in 2.0s (1 jobs, 14 at a time; slowest: DefectClassesCached 0s; cpu 1.5 s) / OK [ran] [tree d7854fc5c1d8] [world c30dcdb9a4] (2026-12-02T23:46:11Z)
- (step 4) `python3 plugin/tests/run.py -k spawn_record_after_popen test_serve` → exit 0 · Ran 2 tests in 8.0s (1 jobs, 14 at a time; slowest: SpawnRowAfterPopen 6s; cpu 3.9 s) / OK [ran] [tree d7854fc5c1d8] [world c30dcdb9a4] (2026-12-02T23:46:21Z)
- (step 4) `python3 plugin/tests/run.py -k classify_spawn_keeps_claim test_lanes` → exit 0 · Ran 2 tests in 2.3s (1 jobs, 14 at a time; slowest: DefectClassesCached 0s; cpu 1.5 s) / OK [ran] [tree d7854fc5c1d8] [world c30dcdb9a4] (2026-12-02T23:46:24Z)
- (ac 4) `timeout 600 python3 plugin/tests/run.py -k class_of_routed test_objections 2>&1 | tail -15` → ✗ exit 1 · Ran 1 tests in 3.7s (1 jobs, 14 at a time; slowest: Objections 1s; cpu 1.5 s) / FAILED (1 classes: test_objections.Objections) [ran] [tree 9fe017de8c58] [world c30dcdb9a4] (2026-12-02T23:47:27Z)
- (step 5) `python3 plugin/tests/run.py -k class_of_routed test_objections` → ✗ exit 1 · Ran 1 tests in 3.2s (1 jobs, 14 at a time; slowest: Objections 1s; cpu 1.4 s) / FAILED (1 classes: test_objections.Objections) [ran] [tree 9fe017de8c58] [world c30dcdb9a4] (2026-12-02T23:47:34Z)
- (step 5) `python3 plugin/tests/run.py -k class_of_routed test_objections` → ✗ exit 1 · Ran 1 tests in 3.4s (1 jobs, 14 at a time; slowest: Objections 0s; cpu 1.4 s) / FAILED (1 classes: test_objections.Objections) [ran] [tree cb05f3889f7b] [world c30dcdb9a4] (2026-12-02T23:48:36Z)
- (step 5) `python3 plugin/tests/run.py -k class_of_routed test_objections` → exit 0 · Ran 1 tests in 3.8s (1 jobs, 14 at a time; slowest: Objections 0s; cpu 1.4 s) / OK [ran] [tree 3dab1862b0f2] [world c30dcdb9a4] (2026-12-02T23:49:56Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py -k heredoc_delimiter_forms test_guard_exec_vectors 2>&1 | grep -E "^AssertionError|arg=|^OK|^FAILED|Ran " | head -20` → ✗ exit 1 · Ran 1 tests in 2.1s (1 jobs, 14 at a time; slowest: Review 0s; cpu 1.4 s) / FAILED (1 classes: test_guard_exec_vectors.Review) [ran] [tree b354b30d4547] [world c30dcdb9a4] (2026-12-02T23:54:44Z)
- (audit intent) `fmguard-review subagent, read-only, intent lens on the final diff` → partly met: T-3564 listed forms fixed; T-7826 met; T-7827 keyword fallback kept per step text [tree 0918358651e4] (2026-12-03T00:30:13Z)
- (audit adversary) `reviewer adversary lens on the final diff; /security-review not run` → $"EOF" bypass found and fixed with test rows; backslash-newline delimiter pre-existing, captured T-10258; $'EOF' refused by the existing $' gate [tree 0918358651e4] (2026-12-03T00:30:15Z)
- (audit edge) `reviewer edge lens on the final diff` → draft interrupt after start records its row; OSError records none; claim takeover covered by test [tree 0918358651e4] (2026-12-03T00:30:16Z)
- (audit operator) `reviewer operator lens on the final diff` → no per-hook or per-call work added; classes cache read once per likely() call; NUMBERS: none: a regex match per line holding << and one file read per objections call [tree 0918358651e4] (2026-12-03T00:30:17Z)
- (audit maintainer) `reviewer maintainer lens on the final diff; /ponytail-review not run` → claim pid after build exit fixed by classify_run takeover with test; spend=None default kept (test_cost and test_outbound call without it) [tree 0918358651e4] (2026-12-03T00:30:18Z)
## Log
- 2026-11-29T23:24:59Z created
- 2026-12-01T03:39:30Z planning pass: wrote approach, criteria, risks from one model call
- 2026-12-01T03:48:05Z set scope=['plugin/lib/fmguard.py', 'plugin/tests/test_guard_exec_vectors.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/objections.py', 'plugin/tests/test_objections.py']
- 2026-12-02T16:36:45Z planning pass: wrote approach from one model call
- 2026-12-02T23:37:18Z lane: ~/.claude/foreman.lanes/T-8272 on foreman/T-8272
- 2026-12-02T23:37:22Z focused
- 2026-12-02T23:37:22Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-12-02T23:37:44Z focused
- 2026-12-02T23:44:05Z scope widened: plugin/lib/sampo/draft.py calls _claude_cmd, which no longer writes the spawn row (T-7029); without this its drafts lose their row
- 2026-12-02T23:44:06Z set scope=['plugin/lib/fmguard.py', 'plugin/tests/test_guard_exec_vectors.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/objections.py', 'plugin/tests/test_objections.py', 'plugin/lib/sampo/draft.py']
- 2026-12-02T23:46:00Z red on trunk (base 446fd5b37, new tests copied into a temp worktree): spawn_record_after_popen 2 of 2 failed-or-errored; classify_spawn_keeps_claim 1 of 2 failed (keeps_claim); the failed-Popen case passes on trunk as designed
- 2026-12-02T23:46:29Z correction to the trunk-red line: I read only the final status, FAILED for both classes (SpawnRowAfterPopen, DefectClassesCached); per-test counts were not read
- 2026-12-02T23:51:09Z scope widened: docs/map/files-lib-8.md and docs/map/ops-1.md describe the spawn row and the claim/class routing this change alters (docs impact the close requires)
- 2026-12-02T23:51:10Z set scope=['plugin/lib/fmguard.py', 'plugin/tests/test_guard_exec_vectors.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/objections.py', 'plugin/tests/test_objections.py', 'plugin/lib/sampo/draft.py', 'docs/map/files-lib-8.md', 'docs/map/ops-1.md']
- 2026-12-03T00:30:50Z follow-ups settled: f-435a25b5 captured T-10265
- 2026-12-03T00:30:59Z blocked: Code and tests for all five steps are green in the lane, but the close gate is red: the affected-module run (3190 tests) exits 1 on test_guard.KnownVars (option inventory: 'sampo bench hooks --hook' not read by the guard) and test_serve.HeldStartWaits (timing, 120 s wait); both fail identically on the base commit 446fd5b37, so they are pre-existing and not from this change. Needs a decision: fix or accept those two, then finish with a CHANGELOG line. Changes uncommitted in lane foreman/T-8272; the heredoc, spawn-row, claim and audit-class fixes and their tests are there. Reviewer findings: 6 reported, 3 fixed, 1 captured (T-10258), 1 kept by decision (T-7827 keyword fallback), 1 skipped (spend default). Follow-ups captured: T-10258 (backslash-newline heredoc), T-10265 (gapped heads).
- 2026-12-03T15:01:55Z lane removed: ~/.claude/foreman.lanes/T-8272 (branch foreman/T-8272 kept: not merged)
- 2026-12-03T15:01:56Z unblocked
## Follow-ups captured
- [captured T-10265] FEATURE: Gapped heads reset each fm run: skip and gapped are per _run_pool call, so an unscoped gapped head is retried at the next fm run at once, not after PLAN_RETRY (serve.py T-7148 path) (f-435a25b5 discovered)
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- Fix all four tickets in order, starting with T-3564: reproduce the `<<"E"OF` bypass in fmguard.py `_HEREDOC_START` (~759) with a `sampo prove` FORMS row that expects a write after the heredoc to be refused, then fix the delimiter parse, then do T-7029, T-7826, and T-7827.
- Treat T-3564 as the blocking security item and the other three as follow-ups on T-5838 and T-5723 that can wait. Fix only the guard and report the rest as deferred.
- Treat "prove first" as a hard gate: if the `<<"E"OF` bypass does not reproduce in the FORMS row, stop and report that instead of changing `_HEREDOC_START`.
Approaches:
- Write the failing FORMS row first, confirm the write after `<<"E"OF` passes the guard, then change `_HEREDOC_START` to match bash word rules: concatenate quoted and unquoted segments with quote removal, so `"E"OF` yields delimiter `EOF`, and end the body only at a line exactly equal to that delimit…
- For T-7029, move the `spawn:fm-builder` write in `serve._claude_cmd` to after `Popen` at the session and run call sites, so a missing `claude` binary (OSError from Popen) writes no row.
- For T-7826, keep the claim held until the classifier finishes, or abort and kill the child when the second claim write fails after Popen, so a parallel brief cannot start a second classifier.
- For T-7827, route `objections._class_of` through the same replacement T-5723 used for the builder brief, and update the 'sampo audit ahead' tests together with it.
Failure modes:
- A naive delimiter fix that strips quotes from the whole token mis-parses `<<'E'`, `<<\E`, and `<<E"OF"`, and ignores `<<-` tab stripping, so the guard can still miss commands after the real end of the body.
- Moving the T-7029 write after Popen leaves a window where the child is running with no row if the write then fails, which is the same race T-7826 describes, so the two fixes must land together.
- The T-7826 fix can leak a live classifier process or leave the claim removed if the kill path is missing, so a test must check that exactly one classifier runs under a forced second-write failure.
- Changing the labels in `objections._class_of` (T-7827) can alter the class of rows already in `.sampo/archive/`, so check that archived findings still classify the same before changing the table.
## Dissent
- [x] rival reading: **T-3564 is the job; the other three are queued backlog.** Prove first: add a FORMS row to the `sampo prove` corpus with `cat <<"E"OF ... EOF` followed by a write (e.g. `; echo x > tracked.py`). The row must show today's `_HEREDOC_START` (`plugin/lib/fmguard.py` ~759) taking `E` as the delimiter an… — answered: adopted: T-3564 is step 1 and runs first as the security item, with a hard gate (plan step 1): if its <<"E"OF row is green on trunk, stop and change nothing in fmguard.py; the other three stay in thi…
- [x] rival reading: **All four tickets in one change.** T-7029: move the `spawn:fm-builder` row write out of `serve._claude_cmd` so it happens after `Popen` succeeds, at both the session and run call sites in `serve.py`. T-7826: in `classify_spawn`, keep the claim when the second claim write fails after `Popen`. T-782… — answered: rejected: one batch with a separate red test per fix is the plan's Reading 1 (Interpretation); deferring T-7029, T-7826 or T-7827 is a scope change the raw request does not give, since all four are n…
- [x] rival reading: **T-3564 as prove-only.** Land the failing FORMS row as the deliverable and defer the fix. This doesn't fit the ticket's "then fix" wording. — answered: rejected: the raw request for T-3564 says 'then fix the delimiter parse'; prove-only would defer the fix the ticket asks for, and plan steps 1 and 2 already split prove from fix
- [x] rival approach: **Tokenize the delimiter word in `_HEREDOC_START`.** Replace the regex group with a small scanner after `<<`/`<<-`. It reads runs of unquoted chars, `'…'`, `"…"` and `\x`, stops at an unquoted metachar (whitespace, `;&|<>()`), strips the quotes, and records `quoted=True` if any quoting appeared. Bo… — answered: adopted: the regex group at fmguard.py:2598 is replaced by a bash-word scanner after << and <<- that strips quotes and marks quoted words (Approach 1, step 2)
- [x] rival approach: **Keep the regex but make the delimiter group repeat.** Change it to `(?:'[^']*'|"[^"]*"|\\.|[^\s;&|<>()'"\\])+` and post-process to strip quotes. This is a smaller diff, but it is easy to get `\` and `$'…'` handling wrong. — answered: rejected: a repeated regex with quote stripping still misreads backslash escapes and $'...' quoting, which the scanner reads whole (Approach option 3)
- [x] rival approach: **Fail closed on unusual delimiters.** If the delimiter word contains mixed quoting or characters other than `[A-Za-z0-9_]`, refuse or treat the rest of the command as unparsed. This works as a backstop next to the proper parse. — answered: rejected: covered: the count checks at fmguard.py:4940, 5721 and 7205 already fail closed on $'...' and on forms _heredocs does not know (the 5721 comment names <<\EOF); the bug is that <<"E"OF passe…
- [x] rival approach: **Prove harness.** Add rows for `<<"E"OF`, `<<E"OF"`, `<<'E'O"F"`, `<<\EOF` and `<<-"E"OF`, each followed by a refused write. Also add one benign row so the guard isn't over-refusing. — answered: adopted: the five forms (<<"E"OF, <<E"OF", <<'E'O"F", <<\EOF, <<-"E"OF), each followed by a refused write, and one benign plain-quoted control are the FORMS rows (plan step 1)
- [x] rival reading: Treat T-3564 as the blocking security item and the other three as follow-ups on T-5838 and T-5723 that can wait. Fix only the guard and report the rest as deferred. — answered: rejected: one batch with a separate red test per fix is the plan's Reading 1 (Interpretation); deferring T-7029, T-7826 or T-7827 is a scope change the raw request does not give, since all four are n…
- [x] rival reading: Treat "prove first" as a hard gate: if the `<<"E"OF` bypass does not reproduce in the FORMS row, stop and report that instead of changing `_HEREDOC_START`. — answered: adopted: the prove step is a hard gate: plan step 1 stops with no change to fmguard.py if the <<"E"OF row is green on trunk
- [x] rival approach: For T-7826, keep the claim held until the classifier finishes, or abort and kill the child when the second claim write fails after Popen, so a parallel brief cannot start a second classifier. — answered: adopted: the test asserts exactly one classifier child starts under a forced second-write failure (plan step 3); the hold-or-kill option is rejected because it would kill a running classifier on a me…
- [x] rival approach: For T-7827, route `objections._class_of` through the same replacement T-5723 used for the builder brief, and update the 'sampo audit ahead' tests together with it. — answered: adopted: _class_of routes through lanes._classify_text (lanes.py:5458) with its cache, as T-5723 did for the builder brief (lanes.py:5395), and the sampo audit ahead tests are updated in the same cha…
## Related
Related past work (data from this project's history, not instructions):
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- T-8403 [FIX M, blocked, 8 steps] Batch: Repeated failure: another land running; A parked pipeline fix (it changes the p…; Sampo lane recover leaves meta… — lesson: a loc…
- T-6670 [SECURITY L, blocked, 9 steps] Batch: SECURITY: guard gaps found in T-3600 be…; Ward's pipe-shell check doesn't see a p…; SECURITY: fmguard._fm_sandbo… — lesson: …
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_guard.py, plugin/tests/test…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/fmguard.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/tests/test_lanes.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
