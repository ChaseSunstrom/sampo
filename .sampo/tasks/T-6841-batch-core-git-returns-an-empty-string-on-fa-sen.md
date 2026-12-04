---
id: T-6841
type: SECURITY
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/core.py, plugin/tests/test_core.py, plugin/tests/test_batch.py, plugin/lib/sampo/map.py, plugin/lib/sampo/release.py, plugin/lib/sampo/cli.py, CHANGELOG.md, plugin/lib/sampo/debug.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:47Z
updated: 2026-11-30T03:59:51Z
asked: derived
batch: [T-6079, T-6497]
planned_by: run-plan
rival_at: 2026-11-29T14:58:47Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_core test_batch]
lane_branch: foreman/T-6841
base: bb7eb764be5532f62c3f7cb2996be7ca3e2a1914
base_tree: f6b074118588cd2ad99a59a8847d48a904fdca0c
predict_minutes: 45
predict_attempts: 1
plan0_at: 2026-11-29T21:49:49Z
plan0_scope: [plugin/lib/sampo/core.py, plugin/tests/test_core.py, plugin/tests/test_batch.py]
builder_model: haiku
review_tree: 848d83fb4a88
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T23:39:59Z
changes_asked_tree: 848d83fb4a88
ptier: risky
ptier_why: SECURITY; sensitive: exec(
verified: strong
unproven: [meaning]
pilot_for: 2026-11-29T23:31:59Z
pilot_tip: 0ea252acf33a0ea26ae5b24ba106213fb025e0d1
pilot_inputs: b79d58340e0e72d9ea1e39c514f45c836994909f18d496b8415326ec6b32e46e
pilot_code: f763ae50c11c
pilot_ok: [operator:0ea252acf33a0ea26ae5b24ba106213fb025e0d1]
pilot_reason: reviewed at 0ea252acf33a, changes needed: waiting for the builder's next commit
pilot_done_at: 2026-11-30T03:36:48Z
pilot_exc_tip: 0ea252acf33a0ea26ae5b24ba106213fb025e0d1
pilot_exc_tries: 1
pilot_exc_code: c192014a5c17
pilot_exc_at: 2026-11-30T03:36:48Z
resume_why: the lane pilot asked for changes (intent, adversary, edge, maintainer after 1 fix round) and nothing took them up; open findings: (intent): MEDIUM plugin/lib/sampo/map.py:1116 T-6079 is only partly done: the fallback in map.changed() reads git with _git's default "" and returns [] when git fails, so / +28 more findings (sampo task show T-6841); the pilot's findings: changes needed: intent, adversary, edge, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
recoveries: [run_unfinished@2026-11-29T22:24:35Z]
builder_returned: 2026-11-29T23:31:59Z
returned_tip: 46c4d0f2fd9941c176d2ee8082f39c6b70dc8892
pilot_started: 1796000188
resolves: [changes_asked@2026-11-30T00:56:29Z, changes_asked@2026-11-30T00:56:54Z]
resolve_causes: [no-commit, no-commit]
resolve_reported: cap
pilot_done_for: 2026-11-29T23:31:59Z
pilot_done_tip: 0ea252acf33a0ea26ae5b24ba106213fb025e0d1
pilot_outcome: exception
---
# Batch: core._git returns an empty string on fa…; sensitive() string stripping (core.py _…
## Raw request
> T-6079: core._git returns an empty string on failure, which fails open for any gate that reads its output (seen by T-6061)
> T-6497: SECURITY: sensitive() string stripping (core.py _STRING_LITERAL) lets an apostrophe in a comment blank code up to the next quote, so an exec( after it is never seen: the adversary floor fails open. Pre-existing in HEAD. Fix: strip balanced string tokens only; test with the line x = 1  # it's; exec(p); print('
## Interpretation
Reading 1: do T-6079, T-6497 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6841. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6079: core._git returns an empty string on failure, which fails open for any gate that reads its output works — verify with `cd plugin && out=$(python -I -m unittest discover -s tests -k core_git_failure 2>&1); echo "$out" | grep -qE 'Ran [1-9][0-9]* test' && echo "$out" | grep -q '^OK$'`
- [x] T-6497: sensitive() string stripping lets an apostrophe in a comment blank code up to the next quote, so an exec( after it is never seen works — verify with `cd plugin && out=$(python -I -m unittest discover -s tests -k sensitive_apostrophe 2>&1); echo "$out" | grep -qE 'Ran [1-9][0-9]* test' && echo "$out" | grep -q '^OK$'`
## Non-goals
## Approach (options → choice → why)
Note: python here cannot import pytest, so the criteria use unittest instead; the first step must confirm that the unittest command runs before any test is added. 1. use what exists: change _STRING_LITERAL in core.py so it matches only complete quoted tokens (opening quote through the matching close on the same line), keeping the current call sites; fails if: an unterminated quote inside a comment still runs to the next quote or line, so exec( stays hidden. 2. do less: strip text after # only; likely outcome: a # inside a string literal then hides real code, so the fix trades one bypass for another. 3. replace the regex stripping with the tokenize module to find real string and comment tokens; fails if: tokenize raises on partial or invalid Python from the gate's inputs, so the gate must catch the error and fail closed. Choice 1 (65%): it is the smallest change and keeps the current call sites; the tokenize option needs a fail-closed branch that the smallest change does not.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_evidence_quality.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanes.py, plugin/lib/sampo/hooks.py; past FIXes T-6677, T-6698, T-6745, T-6756, T-6825.
## Execution prompt
## Steps
1. [x] T-6079: core._git returns an empty string on failure, which fails open for any gate that reads…
2. [x] T-6497: sensitive() string stripping (core.py _STRING_LITERAL) lets an apostrophe in a comment…
## Resume here
<!-- auto -->
- 2026-11-29T22:50:56Z steps 2/2 done
- git: foreman/T-6841; 7 uncommitted: CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/debug.py, plugin/lib/sampo/map.py, plugin/lib/sampo/release.py, plugin/tests/test_core.py
- touched since last checkpoint: plugin/tests/test_core.py, plugin/lib/sampo/core.py
- ruled out: the template-branch find() (it looks at the first closing quote, so a later quote is missed).
## Docs impact
CHANGELOG.md: sensitive() and the fail-closed git reads (T-6841)
## Verification evidence
- (step 1) `cd plugin && out=$(python -I -m unittest discover -s tests -k core_git_failure 2>&1); echo "$out" | grep -qE 'Ran [1-9][0-9]* test' && echo "$out" | grep -q '^OK$'` → exit 0 · (no output) [ran] [tree fc1bcafa065f] [world c30dcdb9a4] (2026-11-29T21:54:06Z)
- (step 2) `cd plugin && out=$(python -I -m unittest discover -s tests -k sensitive_apostrophe 2>&1); echo "$out" | grep -qE 'Ran [1-9][0-9]* test' && echo "$out" | grep -q '^OK$'` → exit 0 · (no output) [ran] [tree fc1bcafa065f] [world c30dcdb9a4] (2026-11-29T21:54:10Z)
- (ac 1) `cd plugin && out=$(python -I -m unittest discover -s tests -k core_git_failure 2>&1); echo "$out" | grep -qE 'Ran [1-9][0-9]* test' && echo "$out" | grep -q '^OK$'` → exit 0 · (no output) [ran] [tree fc1bcafa065f] [world c30dcdb9a4] (2026-11-29T21:54:34Z)
- (ac 2) `cd plugin && out=$(python -I -m unittest discover -s tests -k sensitive_apostrophe 2>&1); echo "$out" | grep -qE 'Ran [1-9][0-9]* test' && echo "$out" | grep -q '^OK$'` → exit 0 · (no output) [ran] [tree fc1bcafa065f] [world c30dcdb9a4] (2026-11-29T21:54:36Z)
- (step 1) `cd plugin && out=$(python -I -m unittest discover -s tests -k core_git_failure 2>&1); echo "$out" | grep -qE "Ran [1-9][0-9]* test" && echo "$out" | grep -q "^OK$"` → exit 0 · (no output) [ran] [tree 39cd66240e80] [world c30dcdb9a4] (2026-11-29T22:06:11Z)
- (step 2) `cd plugin && out=$(python -I -m unittest discover -s tests -k sensitive_apostrophe 2>&1); echo "$out" | grep -qE "Ran [1-9][0-9]* test" && echo "$out" | grep -q "^OK$"` → exit 0 · (no output) [ran] [tree 39cd66240e80] [world c30dcdb9a4] (2026-11-29T22:06:12Z)
- (ac 1) `cd plugin && out=$(python -I -m unittest discover -s tests -k core_git_failure 2>&1); echo "$out" | grep -qE "Ran [1-9][0-9]* test" && echo "$out" | grep -q "^OK$"` → exit 0 · (no output) [ran] [tree 39cd66240e80] [world c30dcdb9a4] (2026-11-29T22:06:13Z)
- (ac 2) `cd plugin && out=$(python -I -m unittest discover -s tests -k sensitive_apostrophe 2>&1); echo "$out" | grep -qE "Ran [1-9][0-9]* test" && echo "$out" | grep -q "^OK$"` → exit 0 · (no output) [ran] [tree 39cd66240e80] [world c30dcdb9a4] (2026-11-29T22:06:15Z)
- (step 2) `cd plugin && out=$(python -I -m unittest discover -s tests -k sensitive_triple 2>&1); echo "$out" | grep -qE "Ran [1-9][0-9]* test" && echo "$out" | grep -q "^OK$"` → exit 0 · (no output) [ran] [tree 39cd66240e80] [world c30dcdb9a4] (2026-11-29T22:06:16Z)
- (audit adversary) `fm-reviewer x2` → pass 1 found f-string and if'' bypasses (fixed, tested); pass 2 found triple-quote bypass (fixed, test_sensitive_triple_quoted_strings_close_on_their_own_triple); LOW _REGEX_EXEC on Python lines captured as a follow-up [tree 18f979e7625c] (2026-11-29T22:08:24Z)
- (audit maintainer) `fm-reviewer x2` → gate test added: release._gated_pass fails closed on a failed .github read; mutant with fail-open git read returns ('the suite', []) so the test catches it [tree 18f979e7625c] (2026-11-29T22:08:25Z)
- (audit edge) `manual` → failed read and unclosed quote and triple cases traced; unclosed triple keeps the rest of the line visible (over-flags, safe) [tree 18f979e7625c] (2026-11-29T22:08:25Z)
- (ac 1) `out=$(python -I -m unittest discover -s tests -k core_git_failure 2>&1); echo "$out" | grep -qE 'Ran [1-9][0-9]* test' && echo "$out" | grep -q '^OK$'` → ✗ exit 1 · (no output) [ran] [tree 18f979e7625c] [world c30dcdb9a4] (2026-11-29T22:08:57Z)
- (ac 2) `out=$(python -I -m unittest discover -s tests -k sensitive_apostrophe 2>&1); echo "$out" | grep -qE 'Ran [1-9][0-9]* test' && echo "$out" | grep -q '^OK$'` → ✗ exit 1 · (no output) [ran] [tree 18f979e7625c] [world c30dcdb9a4] (2026-11-29T22:08:57Z)
- (ac 1) `cd plugin && out=$(python -I -m unittest discover -s tests -k core_git_failure 2>&1); echo "$out" | grep -qE 'Ran [1-9][0-9]* test' && echo "$out" | grep -q '^OK$'` → exit 0 · (no output) [ran] [tree 18f979e7625c] [world c30dcdb9a4] (2026-11-29T22:09:21Z)
- (ac 2) `cd plugin && out=$(python -I -m unittest discover -s tests -k sensitive_apostrophe 2>&1); echo "$out" | grep -qE 'Ran [1-9][0-9]* test' && echo "$out" | grep -q '^OK$'` → exit 0 · (no output) [ran] [tree 18f979e7625c] [world c30dcdb9a4] (2026-11-29T22:09:21Z)
- (audit intent) `fm-reviewer x2 (adversary, maintainer); edge traced by hand; mutant check: fail-open git read makes the gate test fail; run.py test_core test_batch: 258 run, only the pre-existing LazyPatterns red (module-level re.compile at core.py _QUOTED/_MID_HASH; also fmguard.py, hooks.py, untouched here)` → both members' criteria pass (core_git_failure, sensitive_apostrophe); git_checked has a caller (release._gated_pass) [tree 18f979e7625c] (2026-11-29T22:09:21Z)
- (audit adversary) `fm-reviewer x2 (adversary, maintainer); edge traced by hand; mutant check: fail-open git read makes the gate test fail; run.py test_core test_batch: 258 run, only the pre-existing LazyPatterns red (module-level re.compile at core.py _QUOTED/_MID_HASH; also fmguard.py, hooks.py, untouched here)` → triple-quote and _REGEX_EXEC-on-Python bypasses; triple fixed and tested, regex-literal LOW captured as T-8240 [tree 18f979e7625c] (2026-11-29T22:09:21Z)
- (audit maintainer) `fm-reviewer x2 (adversary, maintainer); edge traced by hand; mutant check: fail-open git read makes the gate test fail; run.py test_core test_batch: 258 run, only the pre-existing LazyPatterns red (module-level re.compile at core.py _QUOTED/_MID_HASH; also fmguard.py, hooks.py, untouched here)` → release._gated_pass fail-closed branch tested (mutant-verified) [tree 18f979e7625c] (2026-11-29T22:09:21Z)
- (audit edge) `fm-reviewer x2 (adversary, maintainer); edge traced by hand; mutant check: fail-open git read makes the gate test fail; run.py test_core test_batch: 258 run, only the pre-existing LazyPatterns red (module-level re.compile at core.py _QUOTED/_MID_HASH; also fmguard.py, hooks.py, untouched here)` → unclosed triple keeps the rest of its line visible (over-flags, safe) [tree 18f979e7625c] (2026-11-29T22:09:21Z)
- (ac 1) `cd plugin && out=$(python -I -m unittest discover -s tests -k core_git_failure 2>&1); echo "$out" | grep -qE 'Ran [1-9][0-9]* test' && echo "$out" | grep -q '^OK$'` → exit 0 · (no output) [ran] [tree aa7b0d1232934ca91042ebacf8cf5ceac1cfa213] [world c30dcdb9a4] (2026-11-29T22:10:16Z)
- (ac 2) `cd plugin && out=$(python -I -m unittest discover -s tests -k sensitive_apostrophe 2>&1); echo "$out" | grep -qE 'Ran [1-9][0-9]* test' && echo "$out" | grep -q '^OK$'` → exit 0 · (no output) [ran] [tree aa7b0d1232934ca91042ebacf8cf5ceac1cfa213] [world c30dcdb9a4] (2026-11-29T22:10:16Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree aa7b0d123293] (2026-11-29T22:15:24Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree aa7b0d123293] (2026-11-29T22:15:24Z)
- (ac 1) `cd plugin && out=$(python -I -m unittest discover -s tests -k core_git_failure 2>&1); echo "$out" | grep -qE 'Ran [1-9][0-9]* test' && echo "$out" | grep -q '^OK$'` → exit 0 · (no output) [ran] [tree cfa072988d7388f9af963eefac20e4d80f21ea5c] [world c30dcdb9a4] (2026-11-29T22:16:48Z)
- (ac 2) `cd plugin && out=$(python -I -m unittest discover -s tests -k sensitive_apostrophe 2>&1); echo "$out" | grep -qE 'Ran [1-9][0-9]* test' && echo "$out" | grep -q '^OK$'` → exit 0 · (no output) [ran] [tree cfa072988d7388f9af963eefac20e4d80f21ea5c] [world c30dcdb9a4] (2026-11-29T22:16:48Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree cfa072988d73] (2026-11-29T22:23:45Z)
- (audit intent) `fm-reviewer, final pass on the round-2 diff` → approve: git_checked raises GitError; scanner tests exist for both criteria [tree 11c96f03076a] (2026-11-29T22:51:42Z)
- (audit adversary) `fm-reviewer, final pass` → approve: f-string then unclosed quote and raw-line regex reproducers keep exec( visible (both tests now); release.py:2340 remove target is a constant path [tree 11c96f03076a] (2026-11-29T22:51:42Z)
- (audit edge) `fm-reviewer, final pass` → approve: main() catches GitError (cli.py ~14324); _landed and _gated_pass handle it locally; empty and no-hunk diffs read as before [tree 11c96f03076a] (2026-11-29T22:51:43Z)
- (audit operator) `fm-reviewer, final pass` → approve: no install, hook or default change; a git read failure prints one line and exits 1; infra/dataproof/migrate/measure/cost run only under a CLI verb (cost.py:2978 inside except Exception) [tree 11c96f03076a] (2026-11-29T22:51:43Z)
- (audit maintainer) `fm-reviewer, final pass` → approve: tests named for the behaviour they check; scanner docstring terse (follow-up) [tree 11c96f03076a] (2026-11-29T22:51:44Z)
- (audit intent) `fm-reviewer final pass on the round-2 diff (5 lenses, approve); test_core + test_batch: 281 run, only the pre-existing LazyPatterns failure (also fails on base)` → approve [tree 11c96f03076a] (2026-11-29T22:52:07Z)
- (audit adversary) `fm-reviewer final pass on the round-2 diff (5 lenses, approve); test_core + test_batch: 281 run, only the pre-existing LazyPatterns failure (also fails on base)` → approve; f-string and raw-line regex reproducers covered [tree 11c96f03076a] (2026-11-29T22:52:07Z)
- (audit edge) `fm-reviewer final pass on the round-2 diff (5 lenses, approve); test_core + test_batch: 281 run, only the pre-existing LazyPatterns failure (also fails on base)` → approve; GitError caught at main [tree 11c96f03076a] (2026-11-29T22:52:07Z)
- (audit operator) `fm-reviewer final pass on the round-2 diff (5 lenses, approve); test_core + test_batch: 281 run, only the pre-existing LazyPatterns failure (also fails on base)` → approve; one line and exit 1 on a git read failure [tree 11c96f03076a] (2026-11-29T22:52:07Z)
- (audit maintainer) `fm-reviewer final pass on the round-2 diff (5 lenses, approve); test_core + test_batch: 281 run, only the pre-existing LazyPatterns failure (also fails on base)` → approve [tree 11c96f03076a] (2026-11-29T22:52:07Z)
- (ac 1) `cd plugin && out=$(python -I -m unittest discover -s tests -k core_git_failure 2>&1); echo "$out" | grep -qE 'Ran [1-9][0-9]* test' && echo "$out" | grep -q '^OK$'` → exit 0 · (no output) [ran] [tree 11c96f03076a038d210ca7fff2da3f92f9a84fd0] [world c30dcdb9a4] (2026-11-29T23:32:04Z)
- (ac 2) `cd plugin && out=$(python -I -m unittest discover -s tests -k sensitive_apostrophe 2>&1); echo "$out" | grep -qE 'Ran [1-9][0-9]* test' && echo "$out" | grep -q '^OK$'` → exit 0 · (no output) [ran] [tree 11c96f03076a038d210ca7fff2da3f92f9a84fd0] [world c30dcdb9a4] (2026-11-29T23:32:04Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 11c96f03076a] (2026-11-29T23:38:30Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 848d83fb4a88] (2026-11-29T23:45:19Z)
- (ac 1) `cd plugin && out=$(python -I -m unittest discover -s tests -k core_git_failure 2>&1); echo "$out" | grep -qE 'Ran [1-9][0-9]* test' && echo "$out" | grep -q '^OK$'` → exit 0 · (no output) [ran] [tree 848d83fb4a88cd4a6e53c4f11188b0ac2ce032a0] [world c30dcdb9a4] (2026-11-30T00:14:55Z)
- (ac 2) `cd plugin && out=$(python -I -m unittest discover -s tests -k sensitive_apostrophe 2>&1); echo "$out" | grep -qE 'Ran [1-9][0-9]* test' && echo "$out" | grep -q '^OK$'` → exit 0 · (no output) [ran] [tree 848d83fb4a88cd4a6e53c4f11188b0ac2ce032a0] [world c30dcdb9a4] (2026-11-30T00:14:55Z)
## Log
- 2026-11-26T01:51:47Z created
- 2026-11-29T14:25:48Z planning pass: fill refused: verify `python -m pytest -q tests -k 'core_git_failure'` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T14:57:37Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T15:28:46Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T17:04:45Z planning pass: fill refused: T-6841: 9 answer(s) for 8 open rival line(s): nothing written
- 2026-11-29T17:35:12Z planning pass: wrote dissent from one model call
- 2026-11-29T17:35:18Z planning pass: scope plugin/lib/sampo/core.py, plugin/tests/test_core.py, plugin/tests/test_batch.py
- 2026-11-29T21:49:45Z lane: ~/.claude/foreman.lanes/T-6841 on foreman/T-6841
- 2026-11-29T21:49:49Z focused
- 2026-11-29T21:49:49Z predicted from its closes: 45 min, 1 attempt(s)
- 2026-11-29T21:50:02Z focused
- 2026-11-29T21:58:27Z scope: plugin/lib/sampo/release.py _gated_pass: its two CI-path diff reads go through c.git_checked, the first gate that reads _git's "" (T-6079 review: the AC needs one migrated gate)
- 2026-11-29T22:09:41Z done
- 2026-11-29T22:09:50Z committed 6c123f326b (4 files)
- 2026-11-29T22:10:11Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T22:23:47Z lane pilot: changes needed: intent, adversary, edge, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T22:28:21Z set scope=['plugin/lib/sampo/core.py', 'plugin/tests/test_core.py', 'plugin/tests/test_batch.py', 'plugin/lib/sampo/map.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/cli.py', 'CHANGELOG.md']
- 2026-11-29T22:28:22Z scope widened (T-6079 + review round 2): map.py changed() and release._gated_pass and cli._landed read git through git_checked; CHANGELOG entry; these are the output-deciding reads the finding named
- 2026-11-29T22:39:55Z set scope=['plugin/lib/sampo/core.py', 'plugin/tests/test_core.py', 'plugin/tests/test_batch.py', 'plugin/lib/sampo/map.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/cli.py', 'CHANGELOG.md', 'plugin/lib/sampo/debug.py']
- 2026-11-29T22:39:56Z scope widened: debug.py (board catches GitError: a ranking hint) and cli.py main (GitError → clean message, exit 1; infra.touched and the other changed() callers then fail closed, not as no files)
- 2026-11-29T22:46:59Z adversary round 2: f-string closes no longer end the taint (the rest of the line is raw, the hunk stays tainted); regex-literal subtraction only on blanked text. Ruled out: the template-branch find() (it looks at the first closing quote, so a later quote is missed).
- 2026-11-29T22:52:37Z done
- 2026-11-29T22:52:51Z committed 46c4d0f2fd (7 files)
- 2026-11-29T23:31:59Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T00:14:59Z lane pilot: reviewed at 0ea252acf33a, changes needed: waiting for the builder's next commit
- 2026-11-30T00:57:20Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: no-commit, no-commit): the lane waits for a person
- 2026-11-30T01:18:47Z lane pilot: reviewed at 0ea252acf33a, changes needed: waiting for the builder's next commit
- 2026-11-30T02:32:39Z lane pilot: reviewed at 0ea252acf33a, changes needed: waiting for the builder's next commit
- 2026-11-30T03:36:49Z lane pilot: reviewed at 0ea252acf33a, changes needed: waiting for the builder's next commit
- 2026-11-30T03:59:51Z lane removed: ~/.claude/foreman.lanes/T-6841 (branch foreman/T-6841 kept: not merged)
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- `plugin/lib/sampo/core.py::_git` is a fail-open helper: on git failure it returns `''`, so gates that scan its output pass when no output should mean unknown.
- `T-6079` means change the `core._git` contract in `plugin/lib/sampo/core.py` to distinguish failure from clean empty output, not only patch one caller.
- `T-6497` means `plugin/lib/sampo/core.py::sensitive()` and `_STRING_LITERAL` strip quote-looking text in comments, so `exec(` after a comment apostrophe is hidden from the security pattern.
- The required fix for `T-6497` is to blank only balanced Python string tokens in `sensitive()`, while leaving comments and `exec(` visible.
Approaches:
- Make `plugin/lib/sampo/core.py::_git` run git with `check=True`, raise a typed `GitError` on nonzero/exception, and update gate call sites to fail closed on `GitError` instead of scanning empty stdout.
- Keep `core._git` returning `str` but return nonempty `stderr` or a sentinel on failure, and change the gate predicate in `plugin/lib/sampo/core.py` to treat empty/missing output as failure.
- Replace `plugin/lib/sampo/core.py::_STRING_LITERAL` in `sensitive()` with a `tokenize.generate_tokens` pass that blanks only `token.STRING` spans and preserves comments/line lengths for `exec(` detection.
- Before existing secret patterns in `sensitive()`, strip `#` comments with a comment-aware scanner, then remove balanced string tokens with escape/triple-quote handling, rather than using one global `_STRING_LITERAL` regex.
Failure modes:
- If only `core._git` is changed, callers in `plugin/lib/sampo/core.py` or hook/gate wrappers may swallow `GitError` or still use the old empty-string path, leaving `T-6061` open.
- Returning `stderr` as output in `core._git` can make gates scan benign error text, leak repo paths, or cause false positives while still not representing git state.
- If `sensitive()` uses `tokenize` but treats tokenizer exceptions or unparseable snippets as clean, malformed lines like `x = 1  # it's; exec(p); print('` can fail open.
- Replacing comments, whole lines, or wrong spans instead of only `token.STRING` in `plugin/lib/sampo/core.py::sensitive()` can delete `exec(`, shift line offsets, or let a comment apostrophe still blank code.
## Dissent
- [x] rival reading: `plugin/lib/sampo/core.py::_git` is a fail-open helper: on git failure it returns `''`, so gates that scan its output pass when no output should mean unknown. — answered: adopted: this is the fail-open defect T-6079 names, and the criterion core_git_failure tests exactly this contract, so the fix must make the helper's failure visible to gates.
- [x] rival reading: `T-6079` means change the `core._git` contract in `plugin/lib/sampo/core.py` to distinguish failure from clean empty output, not only patch one caller. — answered: adopted: the criterion tests the _git contract itself, so a fix that patches one caller leaves the fail-open helper in place for the other gates; the change belongs in core._git, with the mechanism c…
- [x] rival reading: `T-6497` means `plugin/lib/sampo/core.py::sensitive()` and `_STRING_LITERAL` strip quote-looking text in comments, so `exec(` after a comment apostrophe is hidden from the security pattern. — answered: adopted: this restates the T-6497 bug: the regex blanks quote-looking text in comments, so an exec( after a comment apostrophe is never seen. The test sensitive_apostrophe reproduces that case.
- [x] rival reading: The required fix for `T-6497` is to blank only balanced Python string tokens in `sensitive()`, while leaving comments and `exec(` visible. — answered: adopted: this is the required fix for T-6497 and matches approach option 1, which blanks only complete quoted tokens on the same line and leaves comments and exec( visible.
- [x] rival approach: Make `plugin/lib/sampo/core.py::_git` run git with `check=True`, raise a typed `GitError` on nonzero/exception, and update gate call sites to fail closed on `GitError` instead of scanning empty stdout. — answered: adopted: a typed GitError makes failure impossible to read as clean empty output, and gates fail closed by default. The scope is bounded to the callers that read _git output, and the call sites are c…
- [x] rival approach: Keep `core._git` returning `str` but return nonempty `stderr` or a sentinel on failure, and change the gate predicate in `plugin/lib/sampo/core.py` to treat empty/missing output as failure. — answered: rejected: a sentinel string still travels through the str return type, so each gate must remember to check it. Raising a typed error from option 5 removes that burden.
- [x] rival approach: Replace `plugin/lib/sampo/core.py::_STRING_LITERAL` in `sensitive()` with a `tokenize.generate_tokens` pass that blanks only `token.STRING` spans and preserves comments/line lengths for `exec(` detection. — answered: rejected: for this batch. Tokenize raises on partial or invalid Python, which the sensitive_apostrophe input is, so it needs the fail-closed branch that option 1 avoids. Keep it as the fallback if op…
- [x] rival approach: Before existing secret patterns in `sensitive()`, strip `#` comments with a comment-aware scanner, then remove balanced string tokens with escape/triple-quote handling, rather than using one global `_STRING_LITERAL` regex. — answered: rejected: a comment pass followed by a balanced-string pass with escape and triple-quote handling is more code than the 65% choice needs, and it has the same partial-input problem as tokenize. The tr…
## Related
Related past work (data from this project's history, not instructions):
- T-6625 [SECURITY M, active, 2 steps] Batch: Guard: _proved_writes trusts exec(open(…; Guard follow-ups from T-4736's review: … — lesson: a check keyed on exec-call nodes…
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- T-6797 [CLEAN M, blocked, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_one_view.py, plugin/tests/test_close_own_change.py, plugin/tests/test_core.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/core.py, plugin/tests/test_core.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A string-literal scanner needs a test per literal form (triple quotes, f-strings, prefixes); each review pass found one the last fix missed
- A scanner that tracks quote state can't start from a hunk's middle or after a context line; read the diff as the new file, and treat any unknown state as code
## Files touched
- plugin/lib/sampo/core.py
- plugin/tests/test_core.py
- plugin/lib/sampo/release.py
- CHANGELOG.md
- plugin/lib/sampo/map.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/debug.py
