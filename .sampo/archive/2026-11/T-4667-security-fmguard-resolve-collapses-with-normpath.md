---
id: T-4667
type: SECURITY
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-14T17:02:47Z
updated: 2026-11-15T00:07:00Z
builder_model: haiku
base: 1dff8583dce24ca5b1f97e12ebfe110ce2c2dd48
base_tree: 08d91c93fffdfac14b8f5225564fe8696ef6f257
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-14T20:26:02Z
plan0_scope: []
builder_returned: 2026-11-14T20:34:28Z
lane_stop: merged 2026-11-14T23:33:30Z
verified: strong
unproven: [meaning]
lane_verified: cd3e1a7fb6904aaf5f8d3fd9aa9bb952f20d6f4f
---
# SECURITY: fmguard._resolve collapses '..' with normpath before judging, so a path…
## Raw request
> SECURITY: fmguard._resolve collapses '..' with normpath before judging, so a path through a scratch symlink is judged lexically in every category (core, state-direct), not only credentials; judge the real path of the un-collapsed token (reviewer note 2026-11-14, after T-4666)
## Interpretation
Reading 1 (chosen): T-4666 (landed today; read plugin/lib/fmguard.py: _Climbed, _resolve, _is_credential, _link_sources, classify_hardlink) made the credentials category judge where a climbing path really goes: _resolve keeps the real path of a token with a '..' part on the returned string (_Climbed.real). The other write categories (core, state-direct, system, outside-project and the rest classify_write returns) still judge only the collapsed path, so '<scratch link>/../<guarded file>' is judged as a scratch path there too. Wanted: classify_write (and the read classifier where a category guards reads) judges both the collapsed path and its real path for every category, the stricter result winning; and three leftovers from T-4666's audit: (a) hardlinks made through interpreter code (os.link in a python -c or heredoc) and rsync -H or cp -a of a credential are judged like ln; (b) _CRED_DIRS and _CRED_FILES compare against the home folder in any letter case; (c) _Climbed.real is lost by any string operation, so it must be read where _resolve returns and passed on explicitly (a tuple or a small record), not carried on a str subclass through later calls. Each proved red first with fixtures in a temp folder. Reading 2 (ruled out): refuse every path with '..'; honest relative paths are everywhere. Reading 3 (ruled out): realpath every token; a cost on every command, and T-4666 showed only climbing tokens need it.
## Assumptions (confidence)
## Acceptance criteria
- [x] a write that climbs with '..' through a scratch symlink to a core, state or system file is judged as that file, a hardlink made by interpreter code from a credential is refused, and home credential folders match in any case — verify with `python3 plugin/tests/run.py test_guard_evasions test_guard_hardening`
- [x] nothing T-4143 and T-4666 released is refused again and the guard's timing holds — verify with `python3 plugin/tests/run.py test_guard_overrefusal test_guard_cpu`
## Non-goals
No new guard category and no change to how a category is granted; honest paths without '..' pay nothing; the rules file is not touched.
## Approach (options → choice → why)
1) use what exists: T-4666's _Climbed/_resolve and its tests (CredentialReleaseWalks in test_guard_evasions.py), classify_write's category list, the interpreter-code scanner the guard already has for writes through python/perl/node (grep how open(..., 'w') in a -c body is found and add os.link/os.symlink/shutil.copy there). Measure: one failing test per category reached by a climb through a scratch symlink (core file, a state file, a system path), one for os.link in interpreter code, one for mixed-case home; then test_guard, test_guard_evasions, test_guard_hardening, test_guard_overrefusal and the guard timing module green. Likely outcome: classify_write called on both paths and merged, under 60 lines; fails if: judging the real path makes honest lane paths (worktrees reached through links) refuse (then say which category and keep the collapsed verdict for a real path inside the same project root). 2) only the generic both-paths rule, leave (a) to (c). Likely outcome: the main hole closed; fails if: interpreter hardlinks stay open. 3) do less: tests as pins that document the gap. fails if: it stays. Choice 1 (80%).
## Risks and rollback
Risk: an honest climbing path through a link is refused where it passed (measured by test_guard_overrefusal). Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] failing tests first; the both-paths rule in the classifiers; interpreter and rsync hardlinks; case-blind home folders; the real path passed explicitly; guard modules green
## Resume here
<!-- auto -->
- 2026-11-14T20:29:47Z step 1/1: failing tests first; the both-paths rule in the classifiers; interpreter and rsync hardlinks; case-blind home folders; the real path passed explicitly; guard modules green
- git: worktree-agent-a63c2ffa37b1c5904; 2 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard_evasions.py
- touched since last checkpoint: plugin/tests/test_guard_evasions.py, plugin/lib/fmguard.py
## Docs impact
none: no docs describe these internals; the new code is commented in place.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard_evasions test_guard_hardening 2>&1 | tail -60` → ✗ exit 1 · Ran 58 tests in 22.1s (25 jobs, 8 at a time; slowest: Mutation 17s, SnapshotForms 5s, Oracle.test_the_allow_corpus_agrees 4s; cpu 29.1 s) / FAILED (2 classes: test_guard_evasions.ClimbThroughLinks, test_guard_evasions.InterpreterHardlinks) [ran] [tree 98f96d46aea5] [world c30dcdb9a4] (2026-11-14T20:31:35Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_evasions test_guard_hardening 2>&1 | tail -30` → exit 0 · Ran 33 tests in 18.4s (5 jobs, 8 at a time; slowest: Mutation 14s, Oracle 3s, SnapshotForms 3s; cpu 20.6 s); 25 more green in the cache / OK [ran] [tree ad15852766ce] [world c30dcdb9a4] (2026-11-14T20:32:34Z)
- (step 1) `python3 plugin/tests/run.py test_guard_evasions test_guard_hardening 2>&1 | tail -30` → exit 0 · Ran 33 tests in 18.4s (5 jobs, 8 at a time; slowest: Mutation 14s, Oracle 3s, SnapshotForms 3s; cpu 20.6 s); 25 more green in the cache / OK [ran] [tree ad15852766ce] [world c30dcdb9a4] (2026-11-14T20:32:34Z)
- (step 1) `python3 plugin/tests/run.py test_guard_evasions test_guard_hardening` → exit 0 · Ran 0 tests in 5.0s (0 jobs, 8 at a time; slowest: ; cpu 3.1 s); 58 more green in the cache / OK [ran] [tree ad15852766ce] [world c30dcdb9a4] (2026-11-14T20:33:08Z)
- (step 1) `python3 plugin/tests/run.py test_guard_overrefusal test_guard_cpu` → exit 0 · Ran 4 tests in 5.9s (1 jobs, 8 at a time; slowest: HeredocFilterTail 0s; cpu 3.7 s); 36 more green in the cache / OK [ran] [tree ad15852766ce] [world c30dcdb9a4] (2026-11-14T20:33:16Z)
- (audit self) `fmguard.py diff spot-read from the main checkout: _walk returns (path, real) and only a token with '..' pays for the realpath; _judge merges the categories of both readings, a category only the real path reaches is worded so no standing yes covers it; interpreter code calling a hardlink API has its quoted literals judged as ln sources; home credential folders compare lower-cased` → pass: new classes ClimbThroughLinks and InterpreterHardlinks red on the start tree, guard, evasions, hardening, overrefusal, cpu and pipes modules green in the lane [tree 5854ad850707] (2026-11-14T20:35:03Z)
- (audit intent) `asked: both readings in every category, interpreter and rsync hardlinks, case-blind home folders, the real path passed explicitly` → pass with one correction to the brief: cp -a and rsync -H make a new inode and cannot launder a credential, so they are pinned as free [tree 5854ad850707] (2026-11-14T20:35:04Z)
- (audit adversary) `climb through a scratch link to core, state, system, confine and brief files by Write, Edit, Read, shell targets and interpreter code; os.link, hardlink_to, linkSync, File.link, perl link; upper-case home folder` → pass with limits captured: interpreter writes are never judged as system at any path; a tracked cd through link/.. still collapses lexically; an aliased link import is caught only by its import line [tree 5854ad850707] (2026-11-14T20:35:04Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_evasions test_guard_hardening` → exit 0 · Ran 28 tests in 36.8s (4 jobs, 8 at a time; slowest: Mutation 27s, Oracle 5s, Trust 2s; cpu 23.3 s; waited 6 s of 37 s wall for a slot (17%), 16 s summed over jobs); 30 more green in the cache / OK [ran] [tree 2c544ecdab07] [world c30dcdb9a4] (2026-11-14T23:35:04Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_overrefusal test_guard_cpu` → exit 0 · Ran 8 tests in 4.6s (3 jobs, 8 at a time; slowest: VisibleVariables 0s, CpuCap 0s, ColdWriteTargets 0s; cpu 2.6 s); 32 more green in the cache / OK [ran] [tree 2c544ecdab07] [world c30dcdb9a4] (2026-11-14T23:35:04Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6feb805c8)` → as recorded before the merge, after lane tip 6feb805c8 [tree 2c544ecdab07] (2026-11-14T23:35:04Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6feb805c8)` → as recorded before the merge, after lane tip 6feb805c8 [tree 2c544ecdab07] (2026-11-14T23:35:04Z)
## Log
- 2026-11-14T17:02:47Z created
- 2026-11-14T17:32:57Z from T-4666's builder and audit: also cover links made by interpreter code and rsync -H; _CRED_DIRS/_CRED_FILES compare case-sensitively against the home folder; _Climbed.real is lost by any string operation on the path, so judge it where _resolve returns
- 2026-11-14T20:25:40Z planned: it has criteria and steps
- 2026-11-14T20:25:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4667.builder.md
- 2026-11-14T20:26:02Z focused
- 2026-11-14T20:26:02Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-14T20:34:28Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T23:33:30Z merged worktree-agent-a63c2ffa37b1c5904 in merge train
- 2026-11-14T23:40:53Z done
- 2026-11-14T23:41:03Z committed 8def13884 (1 file)
- 2026-11-14T23:41:07Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a63c2ffa37b1c5904
- 2026-11-15T00:07:00Z verified: the full suite is green on f2b4aef03, which contains cd3e1a7fb
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4666 [SECURITY M, done, 1 steps] SECURITY: the credentials guard's scratch and template releases can be walked to a real secret (symlink then '..', hardlink, project u…
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- research T-4340-review: Verdict: approve with nits.** I found no CRITICAL or HIGH defect. I could not run commands, so every "met" below comes from reading the code, not…
- decision 2026-11-03: SAMPO_X moves into FOREMAN_X when sampo.core loads and leaves the environment (SAMPO wins); FOREMAN_X is not copied back to SAMPO_X
- similar finished tasks took 1–9 steps
## Close fields
CHANGELOG: A path that climbs with `..` after a symlink is judged by where it really goes in every guard category, interpreter-made hardlinks of a credential are refused, and home credential folders match in any letter case (T-4667).
TITLE: Judge a climb through a link by its real path in every category (T-4667)
LESSON: Carry a resolved path as a returned pair rather than an attribute on a string, because any string operation drops the attribute and the stricter reading silently vanishes.
NUMBERS: none: a guard-correctness change; no metric was measured beyond the green timing test (`test_guard_cpu`).
DOCS: none: no docs describe these internals; the new code is commented in place.
WHY-NOT-CAUGHT: T-4666 fixed only the credentials category and stored the real path on a `str` subclass, so no test asked what the other categories do after a climb; a both-paths test per category would have caught it.
## Measurements
none: a guard-correctness change; no metric was measured beyond the green timing test (`test_guard_cpu`).
## Why not caught
T-4666 fixed only the credentials category and stored the real path on a `str` subclass, so no test asked what the other categories do after a climb; a both-paths test per category would have caught it.
## Lessons
- Carry a resolved path as a returned pair rather than an attribute on a string, because any string operation drops the attribute and the stricter reading silently vanishes.
## Files touched
- plugin/tests/test_guard_evasions.py
- plugin/lib/fmguard.py
- .fm-scratch/probe.py
