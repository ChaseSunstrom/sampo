---
id: T-2282
type: SECURITY
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/prove.py, plugin/lib/sampo/core.py, plugin/tests/test_prove.py, plugin/tests/test_home_slug.py, plugin/lib/sampo/infra.py, plugin/lib/sampo/relproof.py, plugin/lib/sampo/dataproof.py, plugin/lib/sampo/migrate.py, plugin/tests/fixtures/fm_trusting.py, plugin/tests/helpers.py, plugin/tests/test_install.py, install.sh]
depends_on: []
source: discovered
created: 2026-10-31T06:12:29Z
updated: 2026-11-22T06:05:29Z
rival_at: 2026-11-19T14:25:05Z
rival_split: true
builder_model: haiku
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-19T14:26:21Z
plan0_scope: [plugin/lib/sampo/prove.py, plugin/tests/test_prove.py]
builder_returned: 2026-11-19T16:27:40Z
lane_stop: merged 2026-11-21T21:02:57Z
verified: strong
unproven: [infra]
---
# fmprove._trusted reads prove-trusted.json from c.state_dir(), which honours…
## Raw request
> SECURITY: fmprove._trusted reads prove-trusted.json from c.state_dir(), which honours FOREMAN_STATE/FOREMAN_HOME, so a session that sets FOREMAN_STATE to a folder holding its own prove-trusted.json makes any tree 'trusted' and fm prove / fm find --ladder run repo code: an env var counting as consent, against T-2202. Read the trust file only from the real home state (or refuse trust when the state dir is overridden), with a test
## Interpretation
Reading 1 (taken): an environment variable must never grant trust. prove.trusted() reads prove-trusted.json from c.state_dir(), which honours FOREMAN_STATE and FOREMAN_HOME, so a session that points FOREMAN_STATE at a folder holding its own prove-trusted.json makes any tree trusted, and sampo prove, sampo find --ladder, infra and dataproof then run that tree's code without the user's yes (T-2202). Fix: when the state or home is overridden by the environment, no tree is trusted from the file (the per-call --yes-run still works); the lane path (_lane_trusted) inherits it because it calls trusted().
Reading 2: read the trust file from the install's own home, ignoring the environment. Rejected as the main fix: tests and sandboxes set FOREMAN_STATE on purpose, and remember() would then write the real home's file from a test.
A complete version has: trusted() and _trusted() refuse under an override; remember() never writes a trust file a later override-free read would honour from a planted path; every caller (prove, find --ladder, infra, dataproof, migration) gets the refusal with NO_RUN's message; tests for FOREMAN_STATE set, FOREMAN_HOME set, neither set; existing trust tests patch the reader instead of relying on the env.
## Assumptions (confidence)
## Acceptance criteria
- [x] With FOREMAN_STATE pointing at a folder whose prove-trusted.json lists a tree, prove.trusted of that tree is False and so is _lane_trusted; with FOREMAN_HOME overridden the same; with neither set a remembered tree is trusted — verify with `python3 plugin/tests/run.py test_prove`
- [x] sampo prove PATH under such an override refuses to run the tree's tests and prints the NO_RUN message, unless --yes-run is given — verify with `python3 plugin/tests/run.py test_prove test_find`
- [x] The existing trust tests in test_prove, test_find, test_genesis, test_long, test_guard and test_doctor still pass — verify with `python3 plugin/tests/run.py test_prove test_find test_genesis test_long test_guard test_doctor`
## Non-goals
## Approach (options → choice → why)
1. do less: trusted() returns False whenever FOREMAN_STATE or FOREMAN_HOME is set in the environment and differs from the default home; tests that need a trusted tree patch prove._trusted. Likely outcome: no env var can grant trust, about 10 lines plus tests. Fails if: a legitimate run needs trust under an override (selfgate's child gate run sets FOREMAN_STATE): it then asks for --yes-run, which is the safe side.
2. use what exists: the Ward refuses a Bash command that sets FOREMAN_STATE or FOREMAN_HOME for sampo (inline, export, env). Likely outcome: closes the agent's own path. Fails if: a script file or a child process sets it, which the Ward can't always read; it guards the command, not the trust read.
3. Sign the trust file: each entry carries an HMAC keyed by a secret in the user's config, so a planted file has no valid entries. Likely outcome: robust even under overrides. Fails if: the key is readable by the same session that plants the file, so it adds a secret to manage for no real gain.
Choice 1 (85%): it fails closed at the one function every caller goes through, needs no new secret, and the cost (a --yes-run under an override) lands on the safe side.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing tests first: a planted prove-trusted.json under a tmp FOREMAN_STATE (and an overridden FOREMAN_HOME) is not trusted, a no-override remembered tree is, and sampo prove under the override refuses without --yes-run
2. [x] Make _trusted refuse under an override with the reason in the refusal, patch the existing trust tests to the seam, and run the criteria modules
## Resume here
<!-- auto -->
- 2026-11-19T16:13:40Z steps 2/2 done
- git: worktree-agent-a4f95aa7a08ccbdc6; 5 uncommitted: install.sh, plugin/lib/sampo/core.py, plugin/lib/sampo/prove.py, plugin/tests/test_install.py, plugin/tests/test_prove.py
- touched since last checkpoint: plugin/tests/test_home_slug.py, .fm-scratch/edits.json, .fm-scratch/edits2.json, plugin/lib/sampo/dataproof.py, plugin/lib/sampo/infra.py, plugin/lib/sampo/migrate.py, plugin/lib/sampo/relproof.py, plugin/lib/sampo/core.py, install.sh, plugin/tests/test_install.py, plugin/tests/test_prove.py, plugin/lib/sampo/prove.py
## Docs impact
none: no user-facing command or doc describes the trust folder; the not-kept wording is in the CLI output itself
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_prove test_find test_genesis test_long test_guard test_doctor` → exit 0 · (no output) [ran] [tree a939050a0592] [world c30dcdb9a4] (2026-11-19T14:28:47Z)
- (ac 2) `python3 plugin/tests/run.py test_prove test_find test_genesis test_long test_guard test_doctor` → exit 0 · (no output) [ran] [tree a939050a0592] [world c30dcdb9a4] (2026-11-19T14:28:47Z)
- (ac 3) `python3 plugin/tests/run.py test_prove test_find test_genesis test_long test_guard test_doctor` → exit 0 · (no output) [ran] [tree a939050a0592] [world c30dcdb9a4] (2026-11-19T14:28:47Z)
- (step 1) `python3 plugin/tests/run.py test_prove test_find test_genesis test_long test_guard test_doctor` → exit 0 · (no output) [ran] [tree a939050a0592] [world c30dcdb9a4] (2026-11-19T14:28:47Z)
- (step 1) `python3 plugin/tests/run.py test_prove -k TrustUnderAnOverride -k StateOverridden` → exit 0 · Ran 13 tests in 1.5s (2 jobs, 8 at a time; slowest: TrustUnderAnOverride 0s, StateOverridden 0s; cpu 1.0 s) / OK [ran] [tree 39b79d47d847] [world c30dcdb9a4] (2026-11-19T14:54:06Z)
- (ac 1) `python3 plugin/tests/run.py test_prove test_find test_genesis test_long test_guard test_doctor` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree 39b79d47d847] [world c30dcdb9a4] (2026-11-19T14:57:10Z)
- (ac 2) `python3 plugin/tests/run.py test_prove test_find test_genesis test_long test_guard test_doctor` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree 39b79d47d847] [world c30dcdb9a4] (2026-11-19T14:57:10Z)
- (ac 3) `python3 plugin/tests/run.py test_prove test_find test_genesis test_long test_guard test_doctor` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree 39b79d47d847] [world c30dcdb9a4] (2026-11-19T14:57:10Z)
- (step 2) `python3 plugin/tests/run.py test_prove test_find test_genesis test_long test_guard test_doctor` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree 39b79d47d847] [world c30dcdb9a4] (2026-11-19T14:57:10Z)
- (step 2) `python3 plugin/tests/run.py test_prove -k TrustUnderAnOverride -k StateOverridden` → exit 0 · Ran 13 tests in 2.7s (2 jobs, 8 at a time; slowest: TrustUnderAnOverride 1s, StateOverridden 0s; cpu 1.4 s) / OK [ran] [tree 39b79d47d847] [world c30dcdb9a4] (2026-11-19T15:12:16Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_prove test_find test_home_slug test_fast_equiv test_guard test_doctor test_prove_steer test_infra test_migrate` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree e65f11c166bf] [world c30dcdb9a4] (2026-11-19T15:48:47Z)
- (ac 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_prove test_find test_home_slug test_fast_equiv test_guard test_doctor test_prove_steer test_infra test_migrate` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree e65f11c166bf] [world c30dcdb9a4] (2026-11-19T15:48:47Z)
- (step 2) `python3 plugin/tests/run.py test_prove test_home_slug test_fast_equiv -k TrustUnderAnOverride -k StateOverridden -k HomeNames -k Passthrough` → exit 0 · Ran 39 tests in 12.1s (10 jobs, 8 at a time; slowest: Passthrough.test_watched_covers_every_file_the_hook_loads 8s, Passthrough.test_shim_with_binary_decides_and_a_stale_source_defers 1s, TrustUnderAnOverride 0s; cpu 12.4 s; waited 11 s of 12 s wall for a slot (87%), 43 s summed over jobs) / OK [ran] [tree e65f11c166bf] [world c30dcdb9a4] (2026-11-19T16:09:45Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_prove test_find test_home_slug test_fast_equiv test_guard test_doctor test_install` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree 875b0b9761ae] [world c30dcdb9a4] (2026-11-19T16:17:29Z)
- (ac 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_prove test_find test_home_slug test_fast_equiv test_guard test_doctor test_install` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree 875b0b9761ae] [world c30dcdb9a4] (2026-11-19T16:17:29Z)
- (step 2) `python3 plugin/tests/run.py test_prove test_install -k TrustUnderAnOverride -k StateOverridden -k InstallEnv` → exit 0 · Ran 33 tests in 1.6s (3 jobs, 8 at a time; slowest: TrustUnderAnOverride 0s, InstallEnv 0s, StateOverridden 0s; cpu 1.4 s) / OK [ran] [tree 875b0b9761ae] [world c30dcdb9a4] (2026-11-19T16:27:30Z)
- (audit intent) `fm-reviewer 2026-11-19: two security reviews traced every read and write of prove-trusted.json (trusted, _lane_trusted, infra, long, dataproof, migrate, proof_waiting) through _trusted, remember and keep; I read the round-3 _users_own and _real` → met: under any override no tree is trusted and nothing is kept, --yes-run still runs and says the yes was not kept and why; the planted-state end-to-end test fails without the fix [tree 875b0b9761ae] (2026-11-19T16:28:32Z)
- (audit adversary) `fm-reviewer 2026-11-19: probed HOME=/fake, planted XDG state, symlinked second homes, a failed pw lookup, a missing folder, _private on a link versus its target, the check-to-open race, and whether the test fixture is reachable in production` → holds: the one home comes from the account database, realpath runs first so a link reaches only a folder this uid owns and others cannot write; the fixture is imported only by helpers.fm; the race needs a same-uid write to the guarded home [tree 875b0b9761ae] (2026-11-19T16:28:32Z)
- (audit edge) `fm-reviewer 2026-11-19: checked umask 002 folders, the sandbox fallback, a fresh account, selfgate's empty state, night units, lanes and trains` → met after 43de3d911: a 0o775 folder in the user's private group is trusted, one with other members is not, new state folders are 0o700; lanes, trains and night units use the real home and keep trust; a fresh account keeps nothing and says so [tree 875b0b9761ae] (2026-11-19T16:28:32Z)
- (audit operator) `fm-reviewer 2026-11-19: compared the widened files (infra, relproof, dataproof, migrate) with trunk for return values, code paths and exit codes, and costed the per-message check` → met: only text changed there; one pw lookup and about ten stats per ticket; the builder's run of 7 modules (1221 tests incl. test_fast_equiv) passed [tree 875b0b9761ae] (2026-11-19T16:28:32Z)
- (audit maintainer) `fm-reviewer 2026-11-19: checked parity with sampo-fast and copies of the home rule` → met: foreman_home, state_dir, _private and _writable are unchanged (native parity kept) and prove calls core._default_home(base) instead of a fifth copy, pinned in test_home_slug [tree 875b0b9761ae] (2026-11-19T16:28:32Z)
- (ac 1) `python3 plugin/tests/run.py test_prove` → exit 0 · Ran 144 tests in 13.7s (44 jobs, 16 at a time; slowest: ReleaseProof 4s, InfraFinish 4s, MigrationFinish 3s; cpu 37.5 s) / OK [ran] [tree 6d5c3aa15b2f] [world c30dcdb9a4] (2026-11-21T21:05:16Z)
- (ac 2) `python3 plugin/tests/run.py test_prove test_find` → exit 0 · Ran 149 tests in 20.5s (41 jobs, 16 at a time; slowest: FindRenders 12s, FindProve 6s, FindCli.test_exam_finders_arm_runs_fm_find 5s; cpu 53.9 s); 120 more green in the cache / OK [ran] [tree 6d5c3aa15b2f] [world c30dcdb9a4] (2026-11-21T21:05:16Z)
- (ac 3) `python3 plugin/tests/run.py test_prove test_find test_genesis test_long test_guard test_doctor` → ✗ exit 1 · Ran 1234 tests in 77.7s (345 jobs, 16 at a time; slowest: Mutation 36s, ScriptReadSpeed 31s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 26s; cpu 544.6 s; waited 59 s of 78 s wall for a slot (76%), 140 s summed over jobs); 227 more green in the cache / FAILED (3 classes: test_guard.KnownVars, test_doctor.CodeTreeDocs, test_doctor.Checks) [ran] [tree 6d5c3aa15b2f] [world c30dcdb9a4] (2026-11-21T21:05:16Z)
- `fm prove --infra` → ✗ exit 1 · fail     install.sh [shellcheck]: exit 1: In install.sh line 109: | mkdir -p -m 700 "$SAMPO_HOME/state"   # T-2282: private when new (an existing folder keeps its mode): prove's trust reads it | ^-- SC2174 (warning): When used with -p, -m only applies to the deepest directory. / infra: 0 passed, 1 failed, 0 unproven [ran] [tree 6d5c3aa15b2f] [world c30dcdb9a4] (2026-11-21T21:05:16Z)
- (ac 3) `python3 plugin/tests/run.py test_prove test_find test_genesis test_long test_guard test_doctor` → exit 0 · Ran 582 tests in 122.8s (207 jobs, 16 at a time; slowest: Mutation 47s, ScriptReadSpeed 44s, GenerationReview 29s; cpu 428.7 s; waited 107 s of 123 s wall for a slot (87%), 829 s summed over jobs); 1047 more green in the cache / OK [ran] [tree b0d3b76d54f7] [world c30dcdb9a4] (2026-11-22T01:22:43Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree b0d3b76d54f7] [world c30dcdb9a4] (2026-11-22T01:22:43Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 43de3d911)` → as recorded before the merge, after lane tip 43de3d911 [tree b0d3b76d54f7] (2026-11-22T01:22:43Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 43de3d911)` → as recorded before the merge, after lane tip 43de3d911 [tree b0d3b76d54f7] (2026-11-22T01:22:43Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 43de3d911)` → as recorded before the merge, after lane tip 43de3d911 [tree b0d3b76d54f7] (2026-11-22T01:22:43Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 43de3d911)` → as recorded before the merge, after lane tip 43de3d911 [tree b0d3b76d54f7] (2026-11-22T01:22:43Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 43de3d911)` → as recorded before the merge, after lane tip 43de3d911 [tree b0d3b76d54f7] (2026-11-22T01:22:43Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 43de3d911)` → as recorded before the merge, after lane tip 43de3d911 [tree b0d3b76d54f7] (2026-11-22T01:22:43Z)
## Log
- 2026-10-31T06:12:29Z created
- 2026-10-31T06:12:51Z set priority=urgent
- 2026-10-31T06:35:34Z blocked: needs the user (final report): the fix is a guard rule (refuse a session's fm command that overrides FOREMAN_STATE/FOREMAN_HOME); its adversarial cases are guard-bypass forms, which this run must not enumerate (the user's stop); process-local alternatives can all be forged by a session (analysis in Approach)
- 2026-11-06T03:53:55Z unblocked
- 2026-11-19T14:24:39Z set tier=S
- 2026-11-19T14:24:40Z set scope=['plugin/lib/sampo/prove.py', 'plugin/tests/test_prove.py']
- 2026-11-19T14:24:50Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_prove`
- 2026-11-19T14:24:51Z criterion 2 verify: `placeholder` → `python3 plugin/tests/run.py test_prove test_find`
- 2026-11-19T14:24:52Z criterion 3 verify: `placeholder` → `python3 plugin/tests/run.py test_prove test_find test_genesis test_long test_guard test_doctor`
- 2026-11-19T14:24:52Z set status=planned
- 2026-11-19T14:25:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-2282.builder.md
- 2026-11-19T14:26:21Z focused
- 2026-11-19T14:26:21Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-19T14:28:43Z set scope=['plugin/lib/sampo/prove.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_prove.py']
- 2026-11-19T14:28:43Z scope: core.py added so the override test is one shared helper, core.state_overridden(), which T-5372 reuses for trust.json, meta consent keys, ledger approvals and risk_off (audit 2026-11-19)
- 2026-11-19T15:36:22Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T15:45:20Z set scope=['plugin/lib/sampo/prove.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_prove.py', 'plugin/tests/test_home_slug.py', 'plugin/lib/sampo/infra.py', 'plugin/lib/sampo/relproof.py', 'plugin/lib/sampo/dataproof.py', 'plugin/lib/sampo/migrate.py']
- 2026-11-19T16:27:40Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-19T16:28:25Z set scope=['plugin/lib/sampo/prove.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_prove.py', 'plugin/tests/test_home_slug.py', 'plugin/lib/sampo/infra.py', 'plugin/lib/sampo/relproof.py', 'plugin/lib/sampo/dataproof.py', 'plugin/lib/sampo/migrate.py', 'plugin/tests/fixtures/fm_trusting.py', 'plugin/tests/helpers.py', 'plugin/tests/test_install.py']
- 2026-11-19T16:28:29Z set scope=['plugin/lib/sampo/prove.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_prove.py', 'plugin/tests/test_home_slug.py', 'plugin/lib/sampo/infra.py', 'plugin/lib/sampo/relproof.py', 'plugin/lib/sampo/dataproof.py', 'plugin/lib/sampo/migrate.py', 'plugin/tests/fixtures/fm_trusting.py', 'plugin/tests/helpers.py', 'plugin/tests/test_install.py', 'install.sh']
- 2026-11-19T16:28:31Z review nit (LOW) agent-a4f95aa7a08ccbdc6/plugin/lib/sampo/prove.py:197: the private-group test checks gr_mem, which never lists users whose primary gid is that group, so another account given the user's gid as its primary group would pass Fix: also refuse when any pwd entry other than the user has pw_gid equal to the folder's gid (pwd.getpwall scan) if this ever matters
- 2026-11-19T16:28:31Z review nit (LOW) agent-a4f95aa7a08ccbdc6/plugin/lib/sampo/core.py:2174: other makedirs(c.state_dir(), exist_ok=True) sites (budget, hooks, ci, playbooks, doctor, write_atomic) still create the state folder with the umask default; the private-group acceptance covers them Fix: one core.ensure_state_dir() making it 0o700, used by every site
- 2026-11-19T16:28:33Z check started on 43de3d911 (pid 296975, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-2282.log)
- 2026-11-19T16:34:03Z repo-shape modules green on 43de3d911: the check runs the rest without the classes
- 2026-11-19T16:34:03Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T18:57:17Z batch check of 8 lanes was cut off on 43de3d911: each lane is checked alone in turn
- 2026-11-19T21:37:10Z batch check of 8 lanes was cut off on 43de3d911: each lane is checked alone in turn
- 2026-11-21T21:02:57Z merged worktree-agent-a4f95aa7a08ccbdc6 in merge train
- 2026-11-21T21:05:16Z land: close refused: T-2282 not finished; failing (recorded):; ac 3: python3 plugin/tests/run.py test_prove test_find test_genesis test_long test_guard test_doctor → ✗ exit 1 · Ran 1234 tests in 77.7s (345 jobs, 16 at a time; slowest: Mutation 36s, ScriptReadSpeed 31s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 26s; cpu 544.6 s; waited 59 s of 78 s wall for a slot (76%), 140 s summed over… @ c51e730396f9 43de3d911 5655358fee6c
- 2026-11-22T00:36:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T01:22:58Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T01:23:05Z done
- 2026-11-22T01:23:16Z committed 026920cb8 (1 file)
- 2026-11-22T06:05:29Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a4f95aa7a08ccbdc6
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: `fmprove._trusted` must stop honouring an overridden `FOREMAN_STATE`/`FOREMAN_HOME` when locating `prove-trusted.json`. It should read the file only from the real home state dir (e.g. `~/.foreman`, computed without env), so `fm prove` and `fm find --ladder` can't be unlocked by a session…
- Variant: keep using `c.state_dir()`, but if it differs from the real home state dir (i.e. an override is active), `_trusted` returns False, which refuses trust outright. Same security result, different shape: it fails closed under overrides, which may break legitimate test setups and sandboxed runs.
- Broader: the same flaw exists elsewhere. Other consumers of `c.state_dir()` (trust, consent, or allowlist files in `fmguard.py`, `fmhooks.py`, `fmcore.py`) may also treat env-relocated state as consent. The request names only `fmprove._trusted`, so this reading is an audit, not the fix.
- Narrow: only the two entry points (`fm prove`, `fm find --ladder`) get a guard, and `_trusted` itself is left unchanged. This is weaker, since any other caller of `_trusted` stays exposed.
Approaches:
- Add a `real_home_state_dir()` helper beside `state_dir()` in `plugin/lib/fmcore.py` that ignores `FOREMAN_STATE`/`FOREMAN_HOME` (using `Path.home()` or the pwd database entry). `fmprove._trusted` then reads `prove-trusted.json` only from there. Existing `state_dir()` callers stay untouched.
- In `fmprove._trusted`, compare `c.state_dir()` against the real home path and return False when they differ. This is a small diff with no new helper, but it blocks trust for legitimate overrides, including the test suite, so tests need an explicit seam.
- Combine both: read from the real home path and ignore the override. Log or surface a note when an override is set, so users see why trust did not come from the overridden dir.
- Test in `plugin/tests/` (run via `plugin/tests/run.py`): set `FOREMAN_STATE` to a tmp dir containing a valid `prove-trusted.json` for a tree and assert `_trusted(tree)` is False. Add a positive control where the file sits in the real home state (with `HOME` patched to a tmp dir) and assert True. Al…
Failure modes:
- `HOME` is itself env-controlled. If the "real home" is derived from `$HOME`, a session can set `HOME` to a folder with its own `prove-trusted.json` and the bypass survives. Resolve via `pwd.getpwuid(os.getuid()).pw_dir`, and make the test patch that rather than `HOME`.
- Existing tests and fixtures (e.g. `plugin/tests/fixtures/instruments/repo/app.py`, e2e `roundtrip.py`) set `FOREMAN_STATE` to isolate state and probably rely on `_trusted` honouring it. They would break or silently drop to "untrusted", and a test-only escape hatch (an env var or parameter) would re…
- The trust file is written by a different path (a `fm trust` command or similar) that still uses `c.state_dir()`. Writes would land in the overridden dir while reads come from home, so trust can never be granted under an override and the tool looks broken. Alternatively, the writer is where the bypa…
- Symlinks or a writable home state. If the session can write `~/.foreman/prove-trusted.json` directly, or the path resolves through a symlink to an attacker-controlled location, the fix does nothing. `_trusted` should check that the file is owned by the user, is not group/world-writable, and is not …
## Dissent
- [x] rival reading: Variant: keep using `c.state_dir()`, but if it differs from the real home state dir (i.e. an override is active), `_trusted` returns False, which refuses trust outright. Same security result, different shape: it fails closed under overrides, which may break legitimate test setups and sandboxed runs. — answered: adopted: _trusted compares c.state_dir() with the default home's state and refuses trust when they differ (the choice)
- [x] rival reading: Broader: the same flaw exists elsewhere. Other consumers of `c.state_dir()` (trust, consent, or allowlist files in `fmguard.py`, `fmhooks.py`, `fmcore.py`) may also treat env-relocated state as consent. The request names only `fmprove._trusted`, so this reading is an audit, not the fix. — answered: rejected: out of this task's scope; captured as T-5372 (audit every consent file read through state_dir)
- [x] rival reading: Narrow: only the two entry points (`fm prove`, `fm find --ladder`) get a guard, and `_trusted` itself is left unchanged. This is weaker, since any other caller of `_trusted` stays exposed. — answered: rejected: guarding only prove and find --ladder leaves infra, dataproof and migration exposed; the fix sits in trusted(), which all of them call
- [x] rival approach: Add a `real_home_state_dir()` helper beside `state_dir()` in `plugin/lib/fmcore.py` that ignores `FOREMAN_STATE`/`FOREMAN_HOME` (using `Path.home()` or the pwd database entry). `fmprove._trusted` then reads `prove-trusted.json` only from there. Existing `state_dir()` callers stay untouched. — answered: rejected: a helper that reads the real home from HOME or pwd makes remember() and the tests write the user's real trust file, and HOME is an env var too
- [x] rival approach: In `fmprove._trusted`, compare `c.state_dir()` against the real home path and return False when they differ. This is a small diff with no new helper, but it blocks trust for legitimate overrides, including the test suite, so tests need an explicit seam. — answered: adopted: the compare in _trusted with an explicit test seam (tests that need trust patch prove._trusted)
- [x] rival approach: Combine both: read from the real home path and ignore the override. Log or surface a note when an override is set, so users see why trust did not come from the overridden dir. — answered: adopted: the refusal says the state or home is overridden, so the reader sees why trust was not taken; reading the real home is rejected (see 4)
- [x] rival approach: Test in `plugin/tests/` (run via `plugin/tests/run.py`): set `FOREMAN_STATE` to a tmp dir containing a valid `prove-trusted.json` for a tree and assert `_trusted(tree)` is False. Add a positive control where the file sits in the real home state (with `HOME` patched to a tmp dir) and assert True. Al… — answered: adopted: a planted prove-trusted.json under a tmp FOREMAN_STATE is refused, with a positive control where no override is set
## Related
Related past work (data from this project's history, not instructions):
- T-4951 [FIX M, done, 3 steps] A Rust lane that sets CARGO_TARGET_DIR to its own worktree builds a second copy beside… — lesson: A setting written where git won't ignore …
- T-3080 [FIX S, done, 2 steps] Exam runs find the model key: the secrets file's default path comes from the user's real home, not $HOME, which an exam points at a throwaw…
- research T-1284-review: Verdict:** approve with nits. I found no way to make the guard treat an outside write as inside a project, or a project or state write as outside…
- decision 2026-11-03: SAMPO_X moves into FOREMAN_X when sampo.core loads and leaves the environment (SAMPO wins); FOREMAN_X is not copied back to SAMPO_X
- similar finished tasks took 2–3 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_prove.py
## Preflight
Changed in scope since this was planned (2026-10-31): plugin/lib/sampo/prove.py, plugin/tests/test_prove.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: An environment variable can no longer grant prove trust: under FOREMAN_STATE, a moved FOREMAN_HOME, a planted HOME or XDG state, no tree is trusted and `--yes-run` stays the only way to run; trust is kept only in the account's own private state folder (a user-private group's 0o775 counts), new state folders are made 0o700, and a yes that is not kept says why (T-2282).
TITLE: An environment variable never grants prove trust (T-2282)
LESSON: A consent kept in a folder an environment variable can move is a consent the session can write; test the refusal through a process-level seam, never another variable, and check whether a function is mirrored in native code before refactoring it. A check that rejects group-write must be paired with a creator that makes the folder private, or the umask turns the safe default into a permanent refusal.
NUMBERS: none: a security fix, with no metric
DOCS: none: no user-facing command or doc describes the trust folder; the not-kept wording is in the CLI output itself
WHY-NOT-CAUGHT: none: the trust file predates FOREMAN_STATE; no test planted a state folder, and the reviews found the umask and symlink cases, now tested.
## Measurements
none: a security fix, with no metric
## Why not caught
none: the trust file predates FOREMAN_STATE; no test planted a state folder, and the reviews found the umask and symlink cases, now tested.
## Lessons
- A consent kept in a folder an environment variable can move is a consent the session can write; test the refusal through a process-level seam, never another variable, and check whether a function is mirrored in native code before refactoring it. A check that rejects group-write must be paired with a creator that makes the folder private, or the umask turns the safe default into a permanent refusal.
## Files touched
- plugin/lib/sampo/prove.py
- plugin/tests/helpers.py
- plugin/tests/test_prove.py
- plugin/lib/sampo/core.py
- plugin/tests/fixtures/fm_trusting.py
- plugin/tests/test_home_slug.py
- .fm-scratch/edits.json
- .fm-scratch/edits2.json
- plugin/lib/sampo/dataproof.py
- plugin/lib/sampo/infra.py
- plugin/lib/sampo/migrate.py
- plugin/lib/sampo/relproof.py
- install.sh
- plugin/tests/test_install.py
