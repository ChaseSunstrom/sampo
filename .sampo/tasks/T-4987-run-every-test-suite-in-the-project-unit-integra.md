---
id: T-4987
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-18T17:13:03Z
updated: 2026-11-26T01:49:21Z
steer_method_rate: 0.218
batched_in: T-6592
---
# Run every test suite in the project (unit, integration, e2e, doc tests, benchmarks that…
## Raw request
> why don't you limit all of the tests to 1 thread, so everything else is usable
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Run every test suite in the project (unit, integration, e2e, doc tests, benchmarks that run as tests) restricted to a single thread/worker, so tests don't saturate the machine's CPU and other work stays responsive.
- Apply the limit at the source of truth, not per invocation: set it in the project's test configuration for each framework in use (e.g. `RUST_TEST_THREADS=1` or `--test-threads=1` / `.cargo/config.toml` env for cargo; `-p no:xdist`/`-n 0` for pytest; `--runInBand`/`maxWorkers: 1` for jest; `-p 1`/`-…
- Also cap the parallelism of the build and tooling that tests trigger (compiler jobs, e.g. `CARGO_BUILD_JOBS`, `make -j`, bundler/transpiler workers) where it would otherwise spawn many processes, and cap thread pools that tests spin up through env vars (e.g. `RAYON_NUM_THREADS=1`, `OMP_NUM_THREADS=…
- Cover every entry point so the cap can't be bypassed: Makefile/justfile/package.json scripts, CI workflow files, pre-commit hooks, docs (README/CONTRIBUTING/CLAUDE.md) and any wrapper scripts that run tests, keeping them consistent with each other.
- Whenever you run tests yourself, use the capped configuration; if a test is marked or written to require parallelism (concurrency tests, deadlock detection), keep it working under the cap or flag it explicitly rather than silently removing it.
- Optionally wrap heavy test runs in `nice`/`ionice` as an additional courtesy to the rest of the system, without changing results.
- Verify after the change: run the suite and confirm it passes with one thread, check that the effective worker/thread count is 1 (e.g. via process/thread count or the runner's reported workers), and report any tests that fail or become slow or flaky because of the cap.
- Make the change in the working tree only; do not push, merge, or alter shared CI/remote configuration without the user's explicit go-ahead, and say which files were changed.
- Treat this as a standing rule for all future test additions and new frameworks: configure them single-threaded from the start.
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-18T17:13:03Z created
- 2026-11-26T01:49:21Z batched into T-6592
## Follow-ups captured
