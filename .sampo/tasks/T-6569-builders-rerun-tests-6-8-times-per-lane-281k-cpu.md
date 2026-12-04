---
id: T-6569
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/run.py]
depends_on: []
source: user
created: 2026-11-26T00:23:26Z
updated: 2026-11-30T17:24:59Z
asked: verbatim
builder_model: haiku
review_freed: 2026-11-28T01:51:48Z
batched_in: T-8302
---
# Builders rerun tests ~6.8 times per lane (281k CPU s/week, 56% of test CPU). Find which…
## Raw request
> PERF: Builders rerun tests ~6.8 times per lane (281k CPU s/week, 56% of test CPU). Find which runs repeat (run-cache cpu.jsonl origin=builder) and cut them: a step's evidence reuses the last green run on the same tree; builder briefs say run.py -k on the step's tests, the module only once at the end. @plugin/lib/sampo/lanes.py @plugin/tests/run.py DONE-WHEN: a builder's second run of the same tests on an unchanged tree reuses the first :: python3 plugin/tests/run.py test_run_cache -k reuse
## Interpretation
Reading 1 (chosen): builder lanes average ~6.8 run.py runs per lane (cpu.jsonl origin=builder, 281k CPU s/week). Measure which repeat on an unchanged tree and make run.py reuse a green result for the same classes on the same tree (closure-hash cache already exists; find why it misses for builders), and make briefs say -k on the step's tests. Reading 2 (rejected): cap builder runs; rejected, a builder needs its red and green runs.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a second run.py run of the same classes on an unchanged tree reuses the first green result instead of running them — verify with `python3 plugin/tests/run.py test_run_cache -k reuse`
- [ ] builder briefs run each step's tests once per module, not once per step — verify with `python3 plugin/tests/run.py test_lanes -k brief`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: Read cpu.jsonl builder rows grouped by lane/tree, find the repeat pattern (same classes same tree re-ran uncached, or whole modules where -k would do), fix the cache miss and the brief wording; likely outcome: runs per lane roughly halve; fails if: the repeats are on changed trees (then only the brief wording helps). 2. Do less: A per-lane run budget; fails if: builders stall. 3. Builders run only -k always; fails if: module-level regressions slip to land. Choice 1 (70%).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] measure the repeat pattern from cpu.jsonl, write it in the brief log  <- CURRENT
2. [ ] fix the cache miss with a test; tighten the builder brief's test wording
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T00:23:26Z created
- 2026-11-26T01:15:57Z lane: ~/.claude/foreman.lanes/T-6569 on foreman/T-6569
- 2026-11-26T01:16:28Z lane removed: ~/.claude/foreman.lanes/T-6569
- 2026-11-26T01:16:31Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-26T01:25:48Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 98%)
- 2026-11-26T01:46:08Z lane: ~/.claude/foreman.lanes/T-6569 on foreman/T-6569
- 2026-11-26T01:46:41Z lane removed: ~/.claude/foreman.lanes/T-6569
- 2026-11-26T01:46:44Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-27T01:34:42Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-27T02:21:46Z lane: ~/.claude/foreman.lanes/T-6569 on foreman/T-6569
- 2026-11-27T02:22:30Z lane removed: ~/.claude/foreman.lanes/T-6569
- 2026-11-27T02:22:33Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-28T01:51:55Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-29T23:25:33Z batched into T-8302
## Follow-ups captured
- [ ] PERFORMANCE: _plain_runner/_runner_moves re-reads and regex-scans the 220 KB run.py on every runner command's hook (~100 ms per call, measured 2026-11-30); cache by (realpath, mtime_ns, size, inode) (f-a9419ec0 discovered)
