# Sampo: performance, the full procedure

Paths in this file are relative to the skill folder.

SKILL.md is the stub for this skill and names this file; its six steps are in the stub, and the detail is here.

## 1. Baseline

Run the workload several times and record the numbers with their noise band. The method is in `../playbooks/references/perf/benchmark-statistics.md`. Save the command in the brief: `sampo task evidence ID --step 1 --run "<benchmark>"`.

## 2. Find where the time goes

Before guessing, profile: `../playbooks/references/perf/profiling.md` (the biggest frame first). The stack's own profiler and the special cases are listed in `../playbooks/references/perf/INDEX.md`: database queries, regex backtracking, mobile startup, frame budget, latency-critical paths.

## 3. One change, one measurement

`../playbooks/references/perf/benchmark-loop.md`. Keep the change if the gain is outside the noise band; revert it if not. Never bundle two changes.

## 4. Know the code you touch

`sampo graph blast PATH` for what depends on it, `sampo sym PATH:NAME` for its callers. A faster path that fails an existing test is a regression, not a win.

## 5. Record the result

The before and after numbers, from the same command on the same machine, as evidence; then `sampo check --affected --evidence ID`.

## 6. Stop at the target

The criterion names the metric and the target. Further gains are a new task: `sampo capture --source discovered`.
