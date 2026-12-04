---
id: T-8458
type: SECURITY
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/bus.py, plugin/lib/sampo/claims.py, plugin/tests/test_claims.py, plugin/tests/test_pilotsig.py]
depends_on: []
source: user
created: 2026-11-29T23:28:37Z
updated: 2026-12-02T17:20:51Z
asked: derived
batch: [T-8173, T-8174]
inferred_deps: [T-8065]
inferred_why: T-8065: named in its request
planned_by: run-plan
rival_at: 2026-12-02T16:31:00Z
rival_split: true
---
# Batch: Headless children get an allowlisted en…; Lease and claim expiry checks the holde…
## Raw request
> T-8173: SECURITY: headless children get an allowlisted environment instead of the whole parent env (core.py:1501-1504, pilotsig.py:946); secrets and FOREMAN_* overrides do not leak into builders
> CONTEXT: from research brainstorm-20261129 (five recon reports, 2026-11-29); file:line cites in the note. Already tracked and skipped: Rust fast path T-8065, oversize briefs T-8158, speculative trains T-5934, large-file sharing T-8029, stacked lanes T-4460, one reviewer child T-6045, verified findings T-7491, fix-round reconcile T-7087, untrusted resolver text T-5724.
> T-8174: SECURITY: lease and claim expiry checks the holder's liveness (pid plus start time), not the clock alone (bus.py:18, claims.py:40-45); a stale index.lock is removed only when no live git process holds it
> CONTEXT: from research brainstorm-20261129 (five recon reports, 2026-11-29); file:line cites in the note. Already tracked and skipped: Rust fast path T-8065, oversize briefs T-8158, speculative trains T-5934, large-file sharing T-8029, stacked lanes T-4460, one reviewer child T-6045, verified findings T-7491, fix-round reconcile T-7087, untrusted resolver text T-5724.
## Interpretation
Reading 1: do T-8173, T-8174 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8458. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-8173: Headless children get an allowlisted environment instead of the whole parent env… works — verify with `python3 plugin/tests/run.py test_pilotsig -k HeadlessChildEnv`
- [ ] T-8174: Lease and claim expiry checks the holder's liveness (pid plus start time), not the clock… works — verify with `python3 plugin/tests/run.py test_claims -k LeaseLiveness`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the child env build at plugin/lib/sampo/core.py:1501-1504 and plugin/lib/sampo/pilotsig.py:946 gets an allowlist, and the liveness check reuses the pid-plus-start-time read already in the lock code near plugin/lib/sampo/bus.py:18 and plugin/lib/sampo/claims.py:40-45; likely outcome: both new red classes (HeadlessChildEnv, LeaseLiveness) go green with small edits in four files. 2. do less: fix only the headless child env (T-8173) and leave lease and claim liveness (T-8174) to its own plan; likely outcome: one member closes here and the other becomes a second plan that needs its own plan read and gate run. 3. one shared process-and-lock policy module used by every spawn and every expiry check; fails if: it changes every child spawn and every lock in the tree, so the review and the replays cover far more than the two members. Choice 1 (70%): the two members touch different functions (the child env and the expiry check), so their existing seams can carry both in one review without a new module.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-8173: Headless children get an allowlisted environment instead of the whole parent env…  <- CURRENT
2. [ ] T-8174: Lease and claim expiry checks the holder's liveness (pid plus start time), not the clock…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:28:37Z created
- 2026-12-01T03:22:54Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/bus.py', 'plugin/lib/sampo/claims.py', 'plugin/tests/test_claims.py', 'plugin/tests/test_pilotsig.py']
- 2026-12-02T16:29:17Z planning pass: wrote approach, criteria from one model call
- 2026-12-02T17:20:51Z planning pass: wrote dissent from one model call
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- T-8173: in plugin/lib/sampo/core.py:1501-1504 and plugin/lib/sampo/pilotsig.py:946, headless builder children should get a constructed env, not the parent env; the behaviour is no parent secrets or FOREMAN_* overrides in child env.
- T-8174: lease/claim expiry at plugin/lib/sampo/bus.py:18 and plugin/lib/sampo/claims.py:40-45 should be liveness-gated: reclaim only when holder pid plus start time no longer matches a live process, not when the timestamp is old.
- The index.lock clause is a special stale-lock rule: .git/index.lock may be removed only when no live process has that exact file open, even if its mtime/age says stale.
- The request is scoped to the cited paths: core.py/pilotsig.py env construction and bus.py/claims.py expiry/removal; it is not a repo-wide env or lock audit.
Approaches:
- Add an env allowlist helper (e.g. headless_env) in plugin/lib/sampo/core.py and call it at core.py:1501-1504 and pilotsig.py:946; copy only PATH/HOME/USER/LANG/TERM/explicitly needed vars and strip all FOREMAN_* and secret-looking keys.
- Guard child creation with a wrapper such as spawn_headless() in plugin/lib/sampo/core.py/pilotsig.py that accepts only an allowlisted env dict, so call sites cannot pass the whole parent env back into builders.
- For lease/claim liveness, record holder pid and start time at acquisition (bus.py:18 / claims.py:40-45) and compare against /proc/<pid>/stat start_time before reclaim; absence or start-time mismatch means stale.
- For index.lock, implement index_lock_held() by scanning /proc/<pid>/fd for symlinks resolving to the exact .git/index.lock path and verifying liveness; delete only when no live git holder is found.
Failure modes:
- If core.py:1501-1504 or pilotsig.py:946 still passes env=os.environ, or only removes known keys with a denylist, a parent token or FOREMAN_* override can leak into a builder.
- If expiry checks only pid existence or kill(pid, 0), PID reuse makes a new unrelated process look like the lease holder; claims.py:40-45 must compare process start time, not just liveness.
- If index.lock removal uses lock age or a loose cmdline match, it can unlink while a live git process holds .git/index.lock, causing lost lock state or index corruption.
- If /proc start-time is unavailable and the code falls back to clock-only expiry, T-8174 loses its guarantee; the fallback must keep the lease/lock instead of treating it stale.
## Dissent
- [x] rival reading: The index.lock clause is a special stale-lock rule: .git/index.lock may be removed only when no live process has that exact file open, even if its mtime/age says stale. — answered: adopted: the index.lock rule is part of T-8174's own title, so the LeaseLiveness class must also cover a stale .git/index.lock: remove it only when no live process has that exact file open.
- [x] rival reading: The request is scoped to the cited paths: core.py/pilotsig.py env construction and bus.py/claims.py expiry/removal; it is not a repo-wide env or lock audit. — answered: adopted: the brief cites specific paths, so the plan stays scoped to core.py and pilotsig.py env construction and bus.py and claims.py expiry; a repo-wide env or lock audit is out of scope.
- [x] rival approach: Add an env allowlist helper (e.g. headless_env) in plugin/lib/sampo/core.py and call it at core.py:1501-1504 and pilotsig.py:946; copy only PATH/HOME/USER/LANG/TERM/explicitly needed vars and strip all FOREMAN_* and secret-looking keys. — answered: adopted: this is the env plan; headless_env in core.py copies only the allowlisted variables, strips FOREMAN_* and secret-looking keys, and is called at core.py:1501-1504 and pilotsig.py:946.
- [x] rival approach: Guard child creation with a wrapper such as spawn_headless() in plugin/lib/sampo/core.py/pilotsig.py that accepts only an allowlisted env dict, so call sites cannot pass the whole parent env back into builders. — answered: rejected: a spawn_headless wrapper would touch every spawn call site, a third seam beyond the two cited; the allowlist helper at the two cited sites closes the same leak with less change.
- [x] rival approach: For lease/claim liveness, record holder pid and start time at acquisition (bus.py:18 / claims.py:40-45) and compare against /proc/<pid>/stat start_time before reclaim; absence or start-time mismatch means stale. — answered: adopted: this is the lease liveness plan; record holder pid and start time at acquisition in bus.py:18 and claims.py:40-45, and treat a missing record or a start-time mismatch against /proc/<pid>/sta…
- [x] rival approach: For index.lock, implement index_lock_held() by scanning /proc/<pid>/fd for symlinks resolving to the exact .git/index.lock path and verifying liveness; delete only when no live git holder is found. — answered: adopted: needed for the index.lock clause; index_lock_held() scans /proc/<pid>/fd for links to the exact .git/index.lock path and treats an unreadable fd as held, so the lock is deleted only when no …
