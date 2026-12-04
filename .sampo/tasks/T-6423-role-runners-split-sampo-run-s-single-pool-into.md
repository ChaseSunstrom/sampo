---
id: T-6423
type: FEATURE
tier: L
status: blocked
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T15:14:53Z
updated: 2026-12-04T00:57:33Z
asked: verbatim
---
# Role runners: split sampo run's single pool into role pools under one lock: build (Haiku…
## Raw request
> Role runners: split sampo run's single pool into role pools under one lock: build (Haiku lanes, scope-packed), land/verify (one train, neighbour-module tests), chores (offline: cards, summaries, idea passes; locals allowed here as parity shadows), each with its own slot cap and budget; idle pools cost nothing (no session until a task starts). Done when: sampo run --roles build=6,land=1,chores=2 runs them concurrently, a chore never takes a build slot, and per-role cost/throughput shows in sampo cost. User 2026-11-25: 'multiple runners for different aspects... while still being super cheap, fast, efficient'.
## Interpretation
Reading 1 (chosen): sampo run --roles build=N,land=M,chores=K splits the one run process's work into three role pools under the one project run lock: build is the existing lane pool (scope-packed task sessions, cap N), land is the existing single merge worker (cap 1: the train is one at a time, so land>1 is refused), chores is a new pool that works queued offline sampo jobs (a project chore queue of sampo verbs such as cards, summaries, idea passes) in its own slots, never in a build slot; each role has its own slot cap and an optional spend cap, an idle role starts nothing, and sampo cost gets a per-role line (runs, usd, tasks or jobs finished). Reading 2 (ruled out): three separate sampo run processes or systemd units, one per role: the request says under one lock and a chore must never take a build slot, which only one scheduler that owns all the caps can promise; and running several run processes already collides on the run lock.
## Assumptions (confidence)
## Acceptance criteria
- [ ] --roles parses build=N,land=M,chores=K into caps; an unknown role, a repeated role, a non-integer or negative cap, land above 1, and all-zero are refused with a usage error that names the problem; omitting --roles leaves --parallel behaviour unchanged — verify with `python3 plugin/tests/run.py test_run_roles -k parse`
- [ ] with a stub claude, two build tasks and one queued chore, sampo run --roles build=2,land=1,chores=1 starts the chore while the builds run, the chore never counts against or takes a build slot even with build=1 and several chores queued, and every task still merges — verify with `python3 plugin/tests/run.py test_run_roles -k concurrent`
- [ ] multiple runners for different aspects stay super cheap, fast and efficient: an idle role starts no session or process (no chore queued: no chore process; chores=0: a queued chore stays queued), a chore that fails is recorded and does not block build or land, and a role's spend cap stops only that role — verify with `python3 plugin/tests/run.py test_run_roles -k idle`
- [ ] sampo cost --by-role (and --json) prints per role the runs, usd and finished count from the ledger rows run.build, run.land and run.chores — verify with `python3 plugin/tests/run.py test_run_roles -k cost`
- [ ] a chore entry may name a local runner (--runner NAME) so locals are allowed as parity shadows in the chores role only: build and land entries refuse a local runner, and a chore that names one is recorded with its runner in the ledger detail — verify with `python3 plugin/tests/run.py test_run_roles -k local`
- [ ] the existing parallel and cost suites stay green — verify with `python3 plugin/tests/run.py test_parallel test_cost`
## Non-goals
## Approach (options → choice → why)
Option 1: parse --roles in serve.cmd_run into a roles dict (unknown role, a repeat, a non-integer, land above 1, or a total of zero refused with exit 2); build maps to the pool width that --parallel gives today, land to the merge worker, chores to a third ThreadPoolExecutor inside _run_pool fed from a small chore queue (project state file, sampo chores add/list/rm, each entry a sampo verb plus args run through _fm, never a shell string); per-role spend recorded as run.build, run.land, run.chores in the budget ledger and shown by sampo cost --by-role; likely outcome: one scheduler, one lock, small diff in serve.py plus a new roles.py for the parse, the queue and the report, fully testable with a stub claude. Option 2: use-what-exists: only --parallel plus separate processes for chores; likely outcome: a chore can take the run lock or a build slot, no per-role cost, and the done-when (one command, concurrent roles) is not met. Option 3: do-less: parse the flag and map it to --parallel only; fails if a chore ever has to run, since no chore pool exists and the cost line per role is missing. Option 4: a new role scheduler class that replaces _run_pool; fails if the 3000-line pool's re-exec hand-over, usage-limit and merge back-pressure logic regress, since it rewrites what is proven. Choice 1 (75%): extend _run_pool with a third pool and keep every existing path; --roles absent behaves exactly as today.
## Risks and rollback
Risks: the 3000-line _run_pool (re-exec hand-over, usage-limit handling, merge back-pressure) regresses; a chore runs something unsafe; a chore starves the host. Mitigation: --roles absent keeps today path byte for byte (test_parallel stays green), chores are a sampo verb plus args run through _fm never a shell string, the chores cap defaults to 0 so nothing runs unless asked, and idle pools start no process. Rollback: drop --roles from the run line or the service unit; the chore queue file is inert without it; git revert of the one merge.
## Execution prompt
## Steps
1. [ ] Test first in plugin/tests/test_run_roles.py (red today): parse and refusals, concurrent build plus chore with a stub claude, idle roles, per-role cost line  <- CURRENT
2. [ ] Add plugin/lib/sampo/roles.py: parse_roles, the chore queue (state file, add/list/rm, entries are a sampo verb plus args, no shell), and the per-role spend rows and report; register the sampo chores verb and the --roles flag in cli.py
3. [ ] Wire serve.cmd_run and _run_pool: build width from the roles, land stays the one merge worker, a chores ThreadPoolExecutor with its own cap fed from the queue, idle pools start nothing, per-role spend recorded to the budget ledger, roles kept across the re-exec hand-over and the run.state.json publish
4. [ ] Add sampo cost --by-role in cost.py; docs (the run section of the README or docs page) and a changelog.d line; run sampo check --affected and the parallel and cost suites
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T15:14:53Z created
- 2026-12-03T19:04:46Z split by hand into M/S children (a builder takes S or M only): T-10521 parse+build/land caps, T-10522 chores pool (depends 10521), T-10523 cost --by-role (depends 10522); T-6423 stays the parent, close it when all three land
- 2026-12-04T00:57:33Z blocked: split into M children from T-10521 (roles, caps) on; T-10521 is building in the user wave; the parent closes when its children land
## Follow-ups captured
