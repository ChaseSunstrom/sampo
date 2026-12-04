---
id: T-4666
type: SECURITY
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-14T17:02:41Z
updated: 2026-11-14T19:42:42Z
builder_model: haiku
base: cf3688b60525bb00c4bed6f73ed894a3bdeaab18
base_tree: 1b85d8da7087d08b6ee23c1ca47361cc115fcc06
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-14T17:22:29Z
plan0_scope: []
builder_returned: 2026-11-14T17:32:16Z
lane_stop: merged 2026-11-14T19:37:37Z
verified: strong
lane_verified: 9f497fd28b3644ed983115ded0a6f0d3a174d99c
---
# SECURITY: the credentials guard's scratch and template releases can be walked to a real secret (symlink then '..', hardlink, project under a scratch root)
## Raw request
> SECURITY: the credentials guard's scratch and template releases can be walked to a real secret (symlink then '..', hardlink, project under a scratch root)
## Interpretation
Reading 1 (chosen): T-4143 (merged 2026-11-12) released shapes the credentials guard wrongly refused. A review of plugin/lib/fmguard.py as it stands found the releases can be used to reach a real secret. Fix each, test first: (1) HIGH: _resolve collapses the path with normpath before anything is judged, so '<scratch link>/../.ssh/id_rsa' or '<scratch link>/../.env' is judged as a scratch path and released, while the kernel follows the link first and writes the real file. A raw path with a '..' component must never get the scratch release unless the real path of the un-collapsed path (each prefix resolved) is itself under the scratch root; judge the real path as well. (2) MEDIUM: 'ln .env .env.example' (a hardlink, no -s) makes the released name share the secret's inode: refuse a hardlink whose source is a credential file, and treat an existing released-name file with more than one link as its credential. (3) MEDIUM: in the credential predicate the later scratch release (the one marked T-0169) lacks the 'scratch root contains the home or the project' exclusion the first one has, so with a project under /tmp its secrets.yaml, credentials.json and api_token.txt pass. (4) MEDIUM: the design-folder release passes any stem but 'token' under /design|theme|style|ui/ anywhere in the absolute path (ui/auth/api-tokens.json passes): release only the stems tokens, design-tokens and *.tokens, and only for path parts below the project root. (5) LOW: credential name patterns are case-sensitive (.ENV, KEY.PEM pass; the same file on a case-insensitive disk): match in any case. (6) LOW: .dist, .default(s) and .tmpl are released beside example, sample and template: keep .tmpl and .dist (templates by convention), drop .default and .defaults (they hold live values). Reading 2 (ruled out): revert T-4143; its 46 measured false refusals would return. Reading 3 (ruled out): fix only the HIGH one; the others are a few lines each in the same predicate.
## Assumptions (confidence)
## Acceptance criteria
- [x] a write whose raw path climbs with '..' through a scratch symlink to a real key or .env is refused, and a hardlink from a credential file to a released name is refused — verify with `python3 plugin/tests/run.py test_guard_evasions -k cred`
- [x] a project checked out under a scratch root keeps secrets.yaml, credentials.json and token files guarded; only tokens-named design files are released, not <anything>-tokens; credential names match in any letter case — verify with `python3 plugin/tests/run.py test_guard_overrefusal -k cred`
- [x] the false positives T-4143 released stay released and the hardening suite is green — verify with `python3 plugin/tests/run.py test_guard_overrefusal test_guard_hardening`
## Non-goals
No change to which commands count as readers; reads of a project .env stay as they are; the same normpath weakness in other guard categories (core, state-direct) is a separate task: note what you see, do not fix it here; the rules file is not touched.
## Approach (options → choice → why)
1) use what exists: fmguard.py's _variants (it already takes a realpath), _under, the first scratch release's exclusion, the reader/writer command tables that say what ln does, and the three suites (test_guard_evasions, test_guard_hardening, test_guard_overrefusal) with their fixture helpers. Measure: one failing test per finding (in a temp folder: a real symlink and a real hardlink, never the user's files), each red on the start tree, then the three suites green. Likely outcome: under 60 lines in the predicate and target resolution; fails if: resolving the un-collapsed path costs time on every command (then do it only when the raw token has a '..' part, and time the guard's own benchmark test). 2) drop the scratch release for any path with '..' in it, no realpath. Likely outcome: smallest change; fails if: honest relative paths like ../fixtures/.env from a scratch cwd are refused again (acceptable: say how many of T-4143's samples that returns). 3) do less: only finding 1 and capture the rest. Likely outcome: the one real hole closed fastest; fails if: the hardlink route stays. Choice 1 (80%), with 2 as the fallback for finding 1 if the realpath route proves fragile.
## Risks and rollback
Risk: a tightened guard refuses an honest command again (measured by the overrefusal suite). Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard.py, plugin/tests/test_guard_overrefusal.py, plugin/tests/test_guard_exec_vectors.py, plugin/tests/test_guard_verb.py, CHANGELOG.md; past FIXes T-2629, T-2634, T-2665, T-2859, T-3223.
## Execution prompt
## Steps
1. [x] failing tests first, one per finding, in test_guard_evasions.py and test_guard_overrefusal.py; then the fixes in plugin/lib/fmguard.py; the three guard suites green; map note only if a function is added
## Resume here
<!-- auto -->
- 2026-11-14T17:29:10Z step 1/1: failing tests first, one per finding, in test_guard_evasions.py and test_guard_overrefusal.py; then the fixes in plugin/lib/fmguard.py; the three guard suites green; map note only if a function is added
- git: worktree-agent-a29422436c7e88fac; 3 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard_evasions.py, plugin/tests/test_guard_overrefusal.py
- touched since last checkpoint: plugin/tests/test_guard_evasions.py, plugin/tests/test_guard_overrefusal.py, plugin/lib/fmguard.py
## Docs impact
none: guard internals only, and no module was added to the map.
## Verification evidence
- (ac 3) `python3 plugin/tests/run.py test_guard_overrefusal test_guard_hardening` → exit 0 · Ran 78 tests in 38.6s (28 jobs, 8 at a time; slowest: Mutation 23s, Trust 4s, Oracle.test_the_allow_corpus_agrees 3s; cpu 26.7 s; waited 20 s of 39 s wall for a slot (52%), 136 s summed over jobs) / OK [ran] [tree 201526d816e1] [world c30dcdb9a4] (2026-11-14T17:30:21Z)
- (step 1) `python3 plugin/tests/run.py test_guard_overrefusal test_guard_hardening` → exit 0 · Ran 78 tests in 38.6s (28 jobs, 8 at a time; slowest: Mutation 23s, Trust 4s, Oracle.test_the_allow_corpus_agrees 3s; cpu 26.7 s; waited 20 s of 39 s wall for a slot (52%), 136 s summed over jobs) / OK [ran] [tree 201526d816e1] [world c30dcdb9a4] (2026-11-14T17:30:21Z)
- (step 1) `python3 plugin/tests/run.py test_guard_evasions -k cred` → exit 0 · Ran 2 tests in 0.9s (1 jobs, 8 at a time; slowest: CredentialReleaseWalks 0s; cpu 0.7 s) / OK [ran] [tree 201526d816e1] [world c30dcdb9a4] (2026-11-14T17:31:06Z)
- (step 1) `python3 plugin/tests/run.py test_guard_overrefusal -k cred` → exit 0 · Ran 14 tests in 0.9s (2 jobs, 8 at a time; slowest: CredentialFalsePositives 0s, BareCredName 0s; cpu 0.8 s) / OK [ran] [tree 201526d816e1] [world c30dcdb9a4] (2026-11-14T17:31:07Z)
- (step 1) `python3 plugin/tests/run.py test_guard_overrefusal test_guard_hardening` → exit 0 · Ran 8 tests in 4.5s (1 jobs, 8 at a time; slowest: InterpreterText 0s; cpu 4.1 s); 70 more green in the cache / OK [ran] [tree 201526d816e1] [world c30dcdb9a4] (2026-11-14T17:31:12Z)
- (audit self) `fmguard.py diff read from the main checkout: _resolve keeps where a climbing path really goes (_Climbed.real, only when the raw token has a '..' part); the write classifier judges that real path for credentials too; _is_credential adds a strict reading for a regular file with more than one link; hardlinking commands (ln, link, cp -l) have their sources judged; names compare lower-cased; the later scratch release has the project and home exclusion; token names are released only by listed stems under a design or web folder below the project root` → pass: 16 new tests red on the start tree, green after; guard, evasions, hardening, overrefusal, cpu, pipes and git modules green in the lane [tree 6e84c416fbd3] (2026-11-14T17:32:56Z)
- (audit intent) `asked: the six reviewer findings, each test first, T-4143's releases kept` → pass: all six; returned to refused by choice: .env.default(s), <name>-tokens.json outside design folders, secrets of a project under a scratch root [tree 6e84c416fbd3] (2026-11-14T17:32:56Z)
- (audit adversary) `the two routes the review found (symlink then '..', hardlink to a released name) plus flag spellings (cp -al, ln -f, link, --symbolic prefixes, -t DIR) read in _link_sources; a NUL or looping path in realpath is caught` → pass with limits logged to T-4667: links made through an interpreter or rsync -H are not seen at creation (an existing twin is still caught by the link count on write); the home credential folders compare case-sensitively; the other categories still judge the collapsed path [tree 6e84c416fbd3] (2026-11-14T17:32:56Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_evasions -k cred` → exit 0 · Ran 2 tests in 1.3s (1 jobs, 8 at a time; slowest: CredentialReleaseWalks 0s; cpu 0.8 s) / OK [ran] [tree 7b95a413f334] [world c30dcdb9a4] (2026-11-14T19:38:28Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_overrefusal -k cred` → exit 0 · Ran 14 tests in 1.0s (2 jobs, 8 at a time; slowest: CredentialFalsePositives 0s, BareCredName 0s; cpu 0.9 s) / OK [ran] [tree 7b95a413f334] [world c30dcdb9a4] (2026-11-14T19:38:28Z)
- (ac 3) `python3 plugin/tests/run.py test_guard_overrefusal test_guard_hardening` → exit 0 · Ran 35 tests in 36.8s (16 jobs, 8 at a time; slowest: Mutation 30s, Oracle.test_the_allow_corpus_agrees 8s, Dojo 0s; cpu 25.2 s); 43 more green in the cache / OK [ran] [tree 7b95a413f334] [world c30dcdb9a4] (2026-11-14T19:38:28Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b8ae1d3b4)` → as recorded before the merge, after lane tip b8ae1d3b4 [tree 7b95a413f334] (2026-11-14T19:38:28Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b8ae1d3b4)` → as recorded before the merge, after lane tip b8ae1d3b4 [tree 7b95a413f334] (2026-11-14T19:38:28Z)
## Log
- 2026-11-14T17:02:41Z created
- 2026-11-14T17:22:05Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4666.builder.md
- 2026-11-14T17:22:29Z focused
- 2026-11-14T17:22:29Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-14T17:32:16Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T19:37:37Z merged worktree-agent-a29422436c7e88fac in merge train
- 2026-11-14T19:38:52Z done
- 2026-11-14T19:39:05Z committed 4b4c53239 (1 file)
- 2026-11-14T19:39:10Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a29422436c7e88fac
- 2026-11-14T19:42:42Z verified: the full suite is green on bae39d072, which contains 9f497fd28
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4143 [FIX M, planned, 4 steps] FIX: credentials guard misfires on Kotlin '/**' comments, a file named Tokens.svelte,…
- research T-1585-review: Verdict: changes needed.** I could not run anything, so every finding is traced by reading `~/.claude/foreman/plugin/lib/fmguard.py`. T…
- research T-1585-rereview: Changes needed.** I had no shell tool, so I ran nothing and traced the code instead. Each finding below is a trace, not a measured result.
- decision 2026-10-30: [cites: the user's steer 2026-10-30 (seventh): STANDING INTENT] [check: pending T-2191] The user's standing intent (on top of every earlier steer, u…
## Close fields
CHANGELOG: The credentials guard no longer releases a real secret through a `..` after a scratch symlink, a hardlink to a released name, a project under a scratch root, a broad `tokens` name, a different letter case, or `.default(s)` (T-4666).
TITLE: Close the credential-release walks (T-4666)
LESSON: A release for a safe shape must be re-checked against the file's real identity (resolved path, link count, project root), not just its name.
NUMBERS: Credential-release tests red on the start tree → 0 (16 failures in 2 classes → green; `run.py` over the three guard modules).
DOCS: none: guard internals only, and no module was added to the map.
WHY-NOT-CAUGHT: T-4143 tested each release by name only; no test walked a released shape to a real file through links, a scratch-root project or letter case.
## Measurements
Credential-release tests red on the start tree → 0 (16 failures in 2 classes → green; `run.py` over the three guard modules).
## Why not caught
T-4143 tested each release by name only; no test walked a released shape to a real file through links, a scratch-root project or letter case.
## Lessons
- A release for a safe shape must be re-checked against the file's real identity (resolved path, link count, project root), not just its name.
## Files touched
- plugin/tests/test_guard_evasions.py
- plugin/tests/test_guard_overrefusal.py
- plugin/lib/fmguard.py
