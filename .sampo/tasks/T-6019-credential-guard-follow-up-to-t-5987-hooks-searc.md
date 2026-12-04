---
id: T-6019
type: SECURITY
tier: M
status: done
priority: urgent
scope: [plugin/lib/fmguard.py, plugin/lib/sampo/hooks.py, plugin/tests/test_guard.py, plugin/native/crates/sampo-fast/src/main.rs]
depends_on: [T-5987]
source: user
created: 2026-11-22T22:44:55Z
updated: 2026-11-23T00:32:51Z
asked: derived
builder_model: sonnet
base: 468200de4cc2f4df029407fd76c9d3c517adeb2f
base_tree: cb23658e594698f6a1f842618677153adbbc1593
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-11-22T22:52:44Z
plan0_scope: [plugin/lib/fmguard.py, plugin/lib/sampo/hooks.py, plugin/tests/test_guard.py, plugin/native/crates/sampo-fast/src/main.rs]
pilot_for: 2026-11-23T00:16:05Z
review_tree: 2547bb0797ce
pilot_tip: 50b4af38745b6a0faecb154c393937684c695c85
pilot_done_for: 2026-11-23T00:16:05Z
pilot_done_tip: 50b4af38745b6a0faecb154c393937684c695c85
pilot_outcome: changes
builder_returned: 2026-11-23T00:16:05Z
reviewed_tip: 50b4af38745b6a0faecb154c393937684c695c85
ptier: risky
ptier_why: SECURITY; sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py
accepted_tip: 50b4af38745b6a0faecb154c393937684c695c85
accepted_at: 1795392979.2
lane_stop: merged 2026-11-23T00:29:45Z
verified: strong
unproven: [docs]
---
# Credential guard follow-up to T-5987: hooks._search_like builds link roots from unexpanded ~ paths (isdir checks the expanded one), and fmguard's link scan stops at _LINK_SCAN/_LINK_DEPTH and allows: both fail open
## Raw request
> Credential guard follow-up to T-5987: hooks._search_like builds link roots from unexpanded ~ paths (isdir checks the expanded one), and fmguard's link scan stops at _LINK_SCAN/_LINK_DEPTH and allows: both fail open
## Interpretation
T-5987 (now on trunk, merge 183735dff) widened the credential guard to Grep/Glob/MCP file tools, but an automated security review found two fail-open spots: hooks._search_like (~3707) builds link roots with os.path.join(b, s) while the isdir test uses the expanded path, so a '~/...' root is scanned at the wrong path and the prefilter can let a link-reaching search skip the full guard (HIGH); fmguard's link scan (_LINK_DEPTH 6, _LINK_SCAN 4000, ~1038-1055) breaks out when a cap is hit and the result reads as no link (MEDIUM). Reading 1 (chosen): the whole class: every cap or early exit in the guard and its prefilter fails closed, and the prefilter and full guard normalize paths identically, proven by tables walked from the code. Reading 2: patch just the two lines; ruled out, T-5987 itself needed a 7-item round from instance fixes.
## Assumptions (confidence)
## Acceptance criteria
- [x] every cap in the credential guard and its prefilter (link scan, link depth, decode rounds, decoded forms, string length, root count) fails closed: hitting it escalates to the full guard or refuses, a test per cap built by walking the caps' names in fmguard.py and hooks.py; the prefilter and the full guard normalize a path the same way (~, $VAR, case, percent-decoding, base folder), shown by a parity test that drives one table of inputs through both — verify with `python3 plugin/tests/run.py test_guard -k CredentialTools -k GuardCaps -k PrefilterParity`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: fmguard's _Unreadable (already fails closed for unreadable entries) and _search_like's escalate-to-full-guard return True: on any cap hit, _dir_links/_links_below report truncation and _link_hits treats it as a hit; _search_like uses the expanded path and returns True for any ~ or $ in a wildcard argument. Tests: one per cap, the caps found by walking fmguard.py/hooks.py for module-level caps and break-on-count loops; a parity table driven through prefilter and full guard. fails if: caps hit on ordinary project searches (measure: a Grep over the repo root must stay allowed). 2) Resolve every glob match with realpath after expansion instead of walking links. fails if: expansion over home is slow or itself reads credential dir listings. 3) Do less: fix the two flagged lines. fails if: the other caps (decode rounds 3, forms 16, 4096 chars, roots 16) stay fail-open. Choice 1 (80%). Mirror any prefilter change in sampo-fast (test_fast_equiv, MIRRORS hashes, CRED_* constants).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/tests/test_guard_sampo.py, plugin/lib/sampo/core.py, plugin/tests/test_guard_exec_vectors.py, docs/map/files-lib-5.md.
## Execution prompt
## Steps
1. [x] test-first: per-cap fail-closed tests and the prefilter/full-guard parity table, red on trunk
2. [x] fix _search_like roots to use the expanded path (any ~ or $ in a wildcard MCP argument is search-like); _dir_links/_links_below report truncation and it counts as a hit; mirror in sampo-fast if mirrored
3. [x] sweep: every other cap or early break in both files listed with its fail mode in the test; a Grep over the repo root stays allowed
## Resume here
<!-- auto -->
- 2026-11-23T00:08:53Z steps 3/3 done
- git: worktree-agent-ada8e05a1f2d037ff; 0 uncommitted
- touched since last checkpoint: docs/map/ops-2.md, .fm-scratch/time_mcp.py
## Docs impact
none: internal guard behaviour; the cap table is in the `_CapRows` docstring
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard -k CredentialTools -k GuardCaps -k PrefilterParity` → exit 0 · Ran 34 tests in 2.6s (4 jobs, 16 at a time; slowest: PrefilterParity 1s, CredentialTools 1s, CredentialToolsHook 1s; cpu 3.2 s) / OK [ran] [tree 2498b1c1e1fa] [world c30dcdb9a4] (2026-11-22T23:20:56Z)
- `python3 plugin/tests/run.py test_guard -k CredentialTools -k GuardCaps -k PrefilterParity` → ✗ exit 1 · Ran 34 tests in 7.3s (4 jobs, 16 at a time; slowest: PrefilterParity 1s, CredentialToolsHook 1s, CredentialTools 1s; cpu 7.1 s) / FAILED (2 classes: test_guard.GuardCaps, test_guard.PrefilterParity) (start tree + this task's tests) [ran] [tree b826f7ec053b] [world c30dcdb9a4] (2026-11-22T23:21:33Z)
- `python3 plugin/tests/run.py test_guard -k CredentialTools -k GuardCaps -k PrefilterParity` → exit 0 · Ran 34 tests in 2.6s (4 jobs, 16 at a time; slowest: PrefilterParity 1s, CredentialToolsHook 1s, CredentialTools 1s; cpu 3.0 s) / OK [ran] [tree b826f7ec053b] [world c30dcdb9a4] (2026-11-22T23:21:33Z)
- `python3 plugin/tests/run.py test_guard -k CredentialTools -k GuardCaps -k PrefilterParity` → ✗ exit 1 · Ran 41 tests in 7.4s (4 jobs, 16 at a time; slowest: PrefilterParity 1s, CredentialToolsHook 1s, CredentialTools 1s; cpu 7.7 s) / FAILED (3 classes: test_guard.PrefilterParity, test_guard.CredentialTools, test_guard.GuardCaps) (start tree + this task's tests) [ran] [tree cf5bc62bcf0f] [world c30dcdb9a4] (2026-11-22T23:39:05Z)
- `python3 plugin/tests/run.py test_guard -k CredentialTools -k GuardCaps -k PrefilterParity` → exit 0 · Ran 41 tests in 2.6s (4 jobs, 16 at a time; slowest: PrefilterParity 1s, CredentialToolsHook 1s, CredentialTools 1s; cpu 3.3 s) / OK [ran] [tree cf5bc62bcf0f] [world c30dcdb9a4] (2026-11-22T23:39:05Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k CredentialTools -k GuardCaps -k PrefilterParity` → exit 0 · Ran 41 tests in 3.2s (4 jobs, 16 at a time; slowest: PrefilterParity 1s, CredentialToolsHook 1s, CredentialTools 1s; cpu 3.3 s) / OK [ran] [tree cf5bc62bcf0f] [world c30dcdb9a4] (2026-11-22T23:39:56Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree cf5bc62bcf0f] (2026-11-22T23:41:57Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k CredentialTools -k GuardCaps -k PrefilterParity 2>&1 | tail -80` → ✗ exit 1 · Ran 50 tests in 5.7s (4 jobs, 16 at a time; slowest: PrefilterParity 1s, GuardCaps 1s, CredentialToolsHook 1s; cpu 3.9 s) / FAILED (1 classes: test_guard.GuardCaps) [ran] [tree 00afb5dc59aa] [world c30dcdb9a4] (2026-11-22T23:52:02Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k CredentialTools -k GuardCaps -k PrefilterParity 2>&1 | tail -30` → exit 0 · Ran 50 tests in 5.4s (4 jobs, 16 at a time; slowest: PrefilterParity 1s, GuardCaps 1s, CredentialTools 1s; cpu 4.2 s) / OK [ran] [tree fd09cba78a2e] [world c30dcdb9a4] (2026-11-22T23:55:51Z)
- (step 3) `python3 plugin/tests/run.py test_guard -k CredentialTools -k GuardCaps -k PrefilterParity 2>&1 | tail -30` → exit 0 · Ran 50 tests in 5.4s (4 jobs, 16 at a time; slowest: PrefilterParity 1s, GuardCaps 1s, CredentialTools 1s; cpu 4.2 s) / OK [ran] [tree fd09cba78a2e] [world c30dcdb9a4] (2026-11-22T23:55:51Z)
- (step 3) `python3 plugin/tests/run.py test_guard -k CredentialTools -k GuardCaps -k PrefilterParity` → exit 0 · Ran 50 tests in 5.1s (4 jobs, 16 at a time; slowest: PrefilterParity 1s, CredentialToolsHook 1s, GuardCaps 1s; cpu 3.9 s) / OK [ran] [tree e723dc78dc56] [world c30dcdb9a4] (2026-11-23T00:05:57Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k CredentialTools -k GuardCaps -k PrefilterParity 2>&1 | tail -30` → ✗ exit 1 · Ran 50 tests in 7.2s (4 jobs, 16 at a time; slowest: PrefilterParity 1s, GuardCaps 1s, CredentialToolsHook 1s; cpu 4.3 s) / FAILED (1 classes: test_guard.PrefilterParity) [ran] [tree eea4820e2981] [world c30dcdb9a4] (2026-11-23T00:10:38Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k CredentialTools -k GuardCaps -k PrefilterParity 2>&1 | tail -15` → exit 0 · Ran 50 tests in 4.4s (4 jobs, 16 at a time; slowest: PrefilterParity 1s, GuardCaps 1s, CredentialToolsHook 1s; cpu 4.0 s) / OK [ran] [tree ac08c42c8ac4] [world c30dcdb9a4] (2026-11-23T00:10:51Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k CredentialTools -k GuardCaps -k PrefilterParity` → exit 0 · Ran 50 tests in 22.3s (4 jobs, 16 at a time; slowest: GuardCaps 1s, PrefilterParity 1s, CredentialToolsHook 1s; cpu 3.7 s; waited 20 s of 22 s wall for a slot (90%), 62 s summed over jobs) / OK [ran] [tree ac08c42c8ac4] [world c30dcdb9a4] (2026-11-23T00:15:49Z)
- (audit adversary) `pilot review round 1 + builder fix round 90c4b8abb + automated security review fix 50b4af387; builder tried relative ** / */* / no-glob from home with a credential link, a home over budget (_LINK_SCAN=1), a link only under home` → all refused in guard and prefilter escalates; budget exhaustion refuses (_Unreadable -> system); PermissionError refuses [tree 2547bb0797ce] (2026-11-23T00:16:17Z)
- (audit intent) `pilot review round 1 + builder fix round 90c4b8abb + automated security review fix 50b4af387` → every cap fails closed with a cap-by-name walker test; Grep/Glob unwalked with ripgrep no-follow reason tested [tree 2547bb0797ce] (2026-11-23T00:16:17Z)
- (audit edge) `pilot review round 1 + builder fix round 90c4b8abb + automated security review fix 50b4af387` → relative MCP wildcard walked from session folder, home and / under one shared budget; nonexistent base costs one scandir [tree 2547bb0797ce] (2026-11-23T00:16:17Z)
- (audit operator) `pilot review round 1 + builder fix round 90c4b8abb + automated security review fix 50b4af387` → prefilter <=5k entries (<1 ms measured on worktree//usr), guard <=50k (~0.15 s); docs/map ops-2 bullets [tree 2547bb0797ce] (2026-11-23T00:16:18Z)
- (audit maintainer) `pilot review round 1 + builder fix round 90c4b8abb + automated security review fix 50b4af387` → glob/brace parity test (48 globs), mirrored constants pinned, _search_like split, _reset_links in finally [tree 2547bb0797ce] (2026-11-23T00:16:18Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2547bb0797ce] (2026-11-23T00:18:17Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k CredentialTools -k GuardCaps -k PrefilterParity` → exit 0 · Ran 50 tests in 2.6s (4 jobs, 16 at a time; slowest: PrefilterParity 1s, GuardCaps 1s, CredentialToolsHook 1s; cpu 2.8 s) / OK [ran] [tree 79880b3e9c74] [world c30dcdb9a4] (2026-11-23T00:29:57Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 50b4af387)` → as recorded before the merge, after lane tip 50b4af387 [tree 79880b3e9c74] (2026-11-23T00:29:57Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 50b4af387)` → as recorded before the merge, after lane tip 50b4af387 [tree 79880b3e9c74] (2026-11-23T00:29:57Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 50b4af387)` → as recorded before the merge, after lane tip 50b4af387 [tree 79880b3e9c74] (2026-11-23T00:29:57Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 50b4af387)` → as recorded before the merge, after lane tip 50b4af387 [tree 79880b3e9c74] (2026-11-23T00:29:57Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 50b4af387)` → as recorded before the merge, after lane tip 50b4af387 [tree 79880b3e9c74] (2026-11-23T00:29:57Z)
## Log
- 2026-11-22T22:44:55Z created
- 2026-11-22T22:45:02Z set priority=urgent, depends_on=['T-5987'], scope=['plugin/lib/fmguard.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_guard.py', 'plugin/native/crates/sampo-fast/src/main.rs']
- 2026-11-22T22:45:02Z source: automated commit security review of T-5987's branch (HIGH hooks.py:3707 roots built from unexpanded s while isdir tests expanded; MEDIUM fmguard.py:1038-1055 scan cap break allows). T-5987 lands as is: trunk has no Grep/Glob guard at all, so it is strictly safer; this closes the fail-open caps right after.
- 2026-11-22T22:52:32Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6019.builder.md
- 2026-11-22T22:52:44Z focused
- 2026-11-22T22:52:44Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-11-22T23:23:01Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T23:40:14Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-23T00:06:13Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-23T00:08:33Z lane pilot: fm audit run: no verdict for intent (no '## <lens>: ok | changes needed' section in its reply (ended: ...udit lines or the builder's claims. I also did not run the verify command. ## intent: changes needed)), adversary (no '## <lens>: ok | changes needed' section in its reply (ended: ...k of `fmguar
- 2026-11-23T00:16:05Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-23T00:29:45Z merged worktree-agent-ada8e05a1f2d037ff in merge train
- 2026-11-23T00:29:49Z scope: widened by the lane diff reviewed and merged at tip 50b4af387 (land)
- 2026-11-23T00:30:04Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T00:30:07Z done
- 2026-11-23T00:30:07Z land: close commit pending
- 2026-11-23T00:32:50Z committed a7ce7136e (1 file)
- 2026-11-23T00:32:50Z land: close committed
- 2026-11-23T00:32:51Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ada8e05a1f2d037ff
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5987 [SECURITY S, done, 3 steps] Ward's PreToolUse credential guard matches Read only: Grep and Glob over credential… — lesson: A guard keyed on one tool name guards o…
- T-3571 [FEATURE L, done, 4 steps] PERFORMANCE epic (user 2026-11-06: 'rewrite everything to rust or something, way faster… — lesson: A native fast path stays safe only i…
- T-4666 [SECURITY M, done, 1 steps] SECURITY: the credentials guard's scratch and template releases can be walked to a real secret (symlink then '..', hardlink, project u…
- decision 2026-11-02: [costly] T-2663's credential-name exemption reverted; the bare-name refusal stays fail-closed
- similar finished tasks took 1–4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_code_reason.py, plugin/tests/test_code_retry.py, plugin/tests/test_core.py, plugin/tests/test_doctor.py, plugi…
## Close fields
CHANGELOG: The credential guard refuses, never allows, a search whose link walk, glob, path decoding or argument size hits a cap, and the hook's Grep/Glob prefilter builds its link roots from the expanded path (~, $HOME) and mirrors every cap as an escalation (T-6019).
TITLE: Credential guard caps fail closed; prefilter link roots are expanded paths (T-6019)
LESSON: Every cap or early exit in a guard and its prefilter must escalate or refuse, never read as "nothing found"; a prefilter must build its paths the way the guard does, shown by a parity table.
NUMBERS: none: a security fix, no measured metric
DOCS: none: internal guard behaviour; the cap table is in the `_CapRows` docstring
WHY-NOT-CAUGHT: T-5987's tests covered one spelling per tool and no cap; the per-cap table and the spelling-by-tool parity table would have caught both.
LENSES: cost: link walk ≤500k scandir entries per call, run in the prefilter and again in the guard, ~2 s worst case, paid only by huge trees; error: fails closed (refusal, or escalation to the guard); races: the budget and the seen-cache reset at the top of every `_search_findings` call, a tree changing mid-walk is read once; test: `GuardCaps.test_a_link_walk_that_spends_its_entries_is_refused_not_allowed`; input: paths, globs and MCP strings are untrusted, with size, nesting, decoding and line caps all refusing.
## Measurements
none: a security fix, no measured metric
## Why not caught
T-5987's tests covered one spelling per tool and no cap; the per-cap table and the spelling-by-tool parity table would have caught both.
## Lessons
- Every cap or early exit in a guard and its prefilter must escalate or refuse, never read as "nothing found"; a prefilter must build its paths the way the guard does, shown by a parity table.
## Files touched
- plugin/lib/fmguard.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_guard.py
- .fm-scratch/time_prefilter.py
- .fm-scratch/time_walk.py
- .fm-scratch/new_search_like.py
- .fm-scratch/splice.py
- docs/map/ops-2.md
- .fm-scratch/time_mcp.py
- .fm-scratch/time_rel.py
