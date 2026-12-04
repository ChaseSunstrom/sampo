---
id: T-10522
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/roles.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/cli.py, plugin/tests/test_run_roles_chores.py]
depends_on: [T-10521]
source: discovered
created: 2026-12-03T19:04:33Z
updated: 2026-12-03T19:05:23Z
asked: derived
---
# Role runners 2/3 (of T-6423): a chores pool under the same run lock works queued offline sampo jobs in its own slots, never a build slot
## Raw request
> Role runners 2/3 (of T-6423): a chores pool under the same run lock works queued offline sampo jobs in its own slots, never a build slot
## Interpretation
Reading 1 (chosen): the second slice of T-6423: a chores pool under the same run lock. A project chore queue (sampo chores add/list/rm) holds entries that are a sampo verb plus args (cards, summaries, idea passes); sampo run --roles chores=K works them K at a time in their own ThreadPoolExecutor inside _run_pool, never in a build slot, with an optional spend cap per role, and an entry may name a local runner (chores only, as parity shadows). Reading 2 (ruled out): chores as ordinary queued tasks in lanes: they would take build slots and lane merges, which is what the request forbids, and a card or summary job has no checkout to merge.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a project chore queue (sampo chores add/list/rm) holds sampo verb plus args entries, never a shell string; sampo run --roles build=2,land=1,chores=1 starts a queued chore while builds run, and with build=1 and several chores queued a chore never takes the build slot — verify with `python3 plugin/tests/run.py test_run_roles_chores -k concurrent`
- [ ] an idle role starts no session or process (no chore queued: none; chores=0: a queued chore stays queued), a failed chore is recorded and never blocks build or land, and a role's spend cap stops only that role — verify with `python3 plugin/tests/run.py test_run_roles_chores -k idle`
- [ ] a chore entry may name a local runner (--runner NAME) in the chores role only; build and land refuse a local runner — verify with `python3 plugin/tests/run.py test_run_roles_chores -k local`
## Non-goals
## Approach (options → choice → why)
Option 1: a queue file under the project state read by the pool, each entry run through the existing _fm helper (a subprocess of sampo with an argv list, never a shell string); a third ThreadPoolExecutor sized by the chores cap, started lazily so an idle role has no thread work or process; failures recorded and never raised into the build loop; likely outcome: contained diff in roles.py and _run_pool. Option 2: use-what-exists: sampo jobs add records (jobsreg): it is a record of a running job, not a queue, so nothing would start; fails if a queued chore must be started by the run. Option 3: do-less: chores=K only reserves capacity; fails if a chore must run beside builds. Option 4: a separate chores process under its own lock; fails if the request needs one lock and per-role caps in one run. Choice 1 (75%): a lazy third pool fed from a small queue file.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first (red today): concurrent chore beside builds, idle roles, failed chore, local runner  <- CURRENT
2. [ ] Add the chore queue and sampo chores add/list/rm in roles.py and cli.py (verb plus args through _fm, no shell)
3. [ ] Add the chores ThreadPoolExecutor to serve._run_pool with its own cap and spend cap, fed from the queue, kept across the re-exec hand-over; run sampo check --affected and test_parallel
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:04:33Z created
## Follow-ups captured
