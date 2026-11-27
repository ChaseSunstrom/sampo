---
name: performance
description: Use whenever you optimize or improve performance, or something is slow: profile, then measure.
---

# Sampo: performance

No tuning without a number. A PERF task's criterion states the metric and the target. No brief yet → `/sampo:intake` first.

The full procedure, with the playbook paths, is in `references/procedure.md`. Read it before any step, and after a compaction, re-read only your step's `##` section (`grep -n '^## '` lists them): this stub keeps the steps.

1. **Baseline**: run the workload several times, record the noise band, save the command as evidence.
2. **Find where the time goes** before guessing: profile, biggest frame first.
3. **One change, one measurement**: keep it if the gain is outside the noise band, revert it if not.
4. **Know the code you touch**: `sampo graph blast PATH` for dependents, `sampo sym PATH:NAME` for callers.
5. **Record the result** as evidence: before and after from the same command, then `sampo check --affected --evidence ID`.
6. **Stop at the target**: further gains are a new task (`sampo capture --source discovered`).
