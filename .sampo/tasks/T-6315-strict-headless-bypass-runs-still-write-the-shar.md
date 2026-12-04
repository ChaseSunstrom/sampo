---
id: T-6315
type: SECURITY
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T08:08:21Z
updated: 2026-11-26T01:50:42Z
asked: derived
inferred_deps: [T-6237]
inferred_why: T-6237: named in its request
batched_in: T-6719
---
# Strict headless bypass runs still write the shared home package caches (.cache, .npm, .cargo/registry and git, .rustup/tmp, .gradle, .m2, go/pkg, pnpm, bun) and /dev/shm, so one lane can poison a cache another lane's build then runs (T-6237 residual). Point each strict run's cache env (CARGO_HOME parts, npm_config_cache, GOMODCACHE, PIP_CACHE_DIR, XDG_CACHE_HOME…) at a per-lane folder seeded read-only from the shared cache, and drop the write grants
## Raw request
> Strict headless bypass runs still write the shared home package caches (.cache, .npm, .cargo/registry and git, .rustup/tmp, .gradle, .m2, go/pkg, pnpm, bun) and /dev/shm, so one lane can poison a cache another lane's build then runs (T-6237 residual). Point each strict run's cache env (CARGO_HOME parts, npm_config_cache, GOMODCACHE, PIP_CACHE_DIR, XDG_CACHE_HOME…) at a per-lane folder seeded read-only from the shared cache, and drop the write grants
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a strict headless run gets no write grant on any shared home cache and its builds still find their packages — verify with `python3 plugin/tests/run.py test_landlock -k LaneCaches`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: LaneCaches red on trunk (strict writable_for lists no home cache)  <- CURRENT
2. [ ] per-lane cache env for strict runs, seeded read-only; drop the home cache and /dev/shm write grants
3. [ ] adversary review: a lane cannot write a file another lane's build reads
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T08:08:21Z created
- 2026-11-26T01:50:42Z batched into T-6719
## Follow-ups captured
