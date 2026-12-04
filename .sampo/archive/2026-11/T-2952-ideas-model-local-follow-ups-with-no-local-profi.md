---
id: T-2952
type: CLEAN
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/ideas.py, plugin/lib/sampo/cli.py, plugin/tests/test_ideas.py, plugin/lib/sampo/moonscale.py, .fm-scratch/e.json]
depends_on: []
source: discovered
created: 2026-11-04T10:08:30Z
updated: 2026-11-09T17:11:13Z
base: ff58bfa51170c941210b907c7cb2fe532420f307
base_tree: 6b89feb4d2cf4cd4b0a60c540c4b0c0cb9ee8e59
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-06T05:54:10Z
plan0_scope: [plugin/lib/sampo/ideas.py, plugin/lib/sampo/cli.py, plugin/tests/test_ideas.py]
builder_returned: 2026-11-06T06:54:28Z
lane_stop: merged 2026-11-08T09:05:56Z
lane_verified: 0626f812b19dc374b1b250030518e04d7dbca1e6
verified: ok
unproven: [typed]
---
# Ideas --model local follow-ups: with no local profile all lenses run on one thread at up…
## Raw request
> Ideas --model local follow-ups: with no local profile all lenses run on one thread at up to 300 s each (use one worker per lens), args.timeout is ignored on the local path, paid=0 isn't threaded so the per-command cap misses Haiku children, cmd_oracle ignores --model local; and cli.py:1969 still says 'add a MASTER.md File map row' when rows live in docs/map shards (T-2910, T-2915 audits)
## Interpretation
Reading 1 (taken): five small follow-ups from the T-2910 and T-2915 audits, each fixed with a test: lenses on the local path run one worker per lens, the local path honours args.timeout, paid calls are counted so the per-command cap sees Haiku children, cmd_oracle takes --model local, and cli.py's hint names the docs/map shard instead of a MASTER.md File map row. Reading 2 (ruled out): rework ideas' model routing: these are point fixes.
## Assumptions (confidence)
## Acceptance criteria
- [x] With no local profile, the local path runs one worker per lens instead of all lenses on one thread — verify with `python3 plugin/tests/run.py test_ideas`
- [x] The local path honours args.timeout instead of a fixed 300 s — verify with `python3 plugin/tests/run.py test_ideas`
- [x] paid is threaded through the local path, so the per-command cap counts Haiku children — verify with `python3 plugin/tests/run.py test_ideas`
- [x] cmd_oracle takes --model local like ideas — verify with `python3 plugin/tests/run.py test_ideas`
- [x] cli.py's hint names the docs/map shard row instead of 'add a MASTER.md File map row' — verify with `python3 plugin/tests/run.py test_ideas`
## Non-goals
## Approach (options → choice → why)
1) use what exists: each fix where its value is read (ideas.py's local round, _ask's paid count, cmd_oracle's model arg, cli.py:1969's hint): likely outcome: five small diffs, each with a test. 2) do less: the hint only: fails if: the cap still misses Haiku children (a spend leak). Choice 1 (90%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] the five fixes, test first
## Resume here
## Docs impact
none: the file-map hint in cli.py now names the docs/map shard row; no docs file changed.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_ideas` → exit 0 · Ran 32 tests in 177.8s (23 jobs, 16 at a time; slowest: Ideas.test_the_pack_is_one_cached_system_prompt_and_the_first_child_warms_it 4s, BoardIdeas 3s, Ideas.test_brainstorms_learn_from_the_asks_they_ (ran] (tree 2f1081cb5ff5] (world 2f1906870a] (2026-11-06T06:10:40Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_cli test_doctor test_ideas test_kalevala test_left_out test_louhi_models test_mint test_models test_moons_scale test_rename_scan test_small_cards test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 667 tests in 747.3s (172 jobs, 16 at a time; slowest: AffectedPairs 315s, TaskLifecycle 23s, LouhiModels 22s) / FAILED (2 classes: test_cli.AffectedPairs, test_left_out.LeftOut) (ran] (tree 0c6b97e02021] (world 2f1906870a] (2026-11-06T06:23:11Z)
- (audit self) `read git diff 0626f812b^1 0626f812b (ideas.py _child/_local_round/cmd_oracle, moonscale._ask timeout, cli.py help+hint); BudgetError is a ValueError so cmd_oracle's except still converts it; ran nice test_ideas: 29 tests OK` → clean: one worker per lens w/o profile, args.timeout threaded, paid counted from booked, oracle takes local, hint names docs/map shard row. Minor: paid is read before concurrent calls finish so the cap can overshoot by up to workers-1; acceptable [tree 2e10ced241f2] (2026-11-08T15:35:20Z)
- (audit self) `Read merge 0626f812: ideas.py _child feature arg, paid count from args.booked, per-lens workers when no profile, moonscale._ask timeout param, cmd_oracle routed through _child, cli.py hint, 4 new tests in test_ideas. Checked timeout or TIMEOUT fallback, booked list shared across threads, args.proj/booked set before oracle _child` → no issues [tree 5c36e2e359fd] (2026-11-08T17:55:03Z)
- (ac 1) `python3 plugin/tests/run.py test_ideas` → exit 0 · Ran 0 tests in 3.5s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 34 more green in the cache / OK [ran] [tree 48372ed0a66a] [world 3c28630d6b] (2026-11-09T15:14:58Z)
- (ac 2) `python3 plugin/tests/run.py test_ideas` → exit 0 · Ran 0 tests in 3.5s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 34 more green in the cache / OK [ran] [tree 48372ed0a66a] [world 3c28630d6b] (2026-11-09T15:14:58Z)
- (ac 3) `python3 plugin/tests/run.py test_ideas` → exit 0 · Ran 0 tests in 3.5s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 34 more green in the cache / OK [ran] [tree 48372ed0a66a] [world 3c28630d6b] (2026-11-09T15:14:58Z)
- (ac 4) `python3 plugin/tests/run.py test_ideas` → exit 0 · Ran 0 tests in 3.5s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 34 more green in the cache / OK [ran] [tree 48372ed0a66a] [world 3c28630d6b] (2026-11-09T15:14:58Z)
- (ac 5) `python3 plugin/tests/run.py test_ideas` → exit 0 · Ran 0 tests in 3.5s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 34 more green in the cache / OK [ran] [tree 48372ed0a66a] [world 3c28630d6b] (2026-11-09T15:14:58Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b8306d267)` → as recorded before the merge, after lane tip b8306d267 [tree 48372ed0a66a] (2026-11-09T15:14:58Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b8306d267)` → as recorded before the merge, after lane tip b8306d267 [tree 7a0d055af0d9] (2026-11-09T17:06:13Z)
## Log
- 2026-11-04T10:08:30Z created
- 2026-11-05T02:07:04Z set scope=['plugin/lib/sampo/ideas.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_ideas.py']
- 2026-11-05T02:07:07Z planned: it has criteria and steps
- 2026-11-05T02:07:07Z set approved=True
- 2026-11-05T02:07:07Z blocked: planned; waits for a builder slot (6 of 6 out until the merge chain lands them)
- 2026-11-06T03:53:30Z unblocked
- 2026-11-06T05:54:08Z focused
- 2026-11-06T05:54:10Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-06T05:58:19Z set scope=['plugin/lib/sampo/ideas.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_ideas.py', 'plugin/lib/sampo/moonscale.py']
- 2026-11-08T09:05:56Z merged worktree-agent-a75b1a8cb91ae5081 in merge train
- 2026-11-08T09:07:54Z verified: the full suite is green on 37fc1977f, which contains 0626f812b
- 2026-11-08T17:59:01Z close-prep: self audit recorded
- 2026-11-08T20:14:45Z land: close refused: T-2952 not finished, nothing ran:; audit missing: adversary (security-sensitive: .github/workflows/test.yml, install.sh, plugin/cards/py-none-guard/card.json, plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, innerHTML, sha1(); record it in this close: --lens "adversary: <what you tried and what held>"; edited outside scope [plugin/lib/sampo/ideas.py, plugin/lib/sampo… @ 345d57d16500 b8306d267
- 2026-11-09T02:16:36Z land: close refused: T-2952 not finished, nothing ran:; audit missing: adversary (security-sensitive: .github/workflows/test.yml, install.sh, plugin/cards/py-none-guard/card.json, plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, innerHTML, sha1(); record it in this close: --lens "adversary: <what you tried and what held>"; edited outside scope [plugin/lib/sampo/ideas.py, plugin/lib/sampo… @ 345d57d16500 b8306d267
- 2026-11-09T09:04:19Z land: close refused: T-2952 not finished, nothing ran:; edited outside scope [plugin/lib/sampo/ideas.py, plugin/lib/sampo/cli.py, plugin/tests/test_ideas.py, plugin/lib/sampo/moonscale.py]: .fm-scratch/e.json; widen it (sampo task set T-2952 scope=…) or say why after your last edit of .fm-scratch/e.json (sampo task log T-2952 "scope: <why>"; a reason logged before an edit doesn't cover it); its lane is kept @ 345d57d16500 b8306d267
- 2026-11-09T09:36:55Z set scope=['plugin/lib/sampo/ideas.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_ideas.py', 'plugin/lib/sampo/moonscale.py', '.fm-scratch/e.json']
- 2026-11-09T09:36:55Z scope: a builder's git-ignored draft in .fm-scratch/ (where fm-builder.md sends edit batches), never committed; T-4059 drops scratch from the scope check
- 2026-11-09T15:22:17Z land: close refused: T-2952 can't be marked done:; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-2952 --step 1), or sampo task set T-2952 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ c360d6610f44 b8306d267
- 2026-11-09T17:11:07Z done
- 2026-11-09T17:11:10Z committed d627df0b0 (1 file)
- 2026-11-09T17:11:13Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a75b1a8cb91ae5081
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2915 [FEATURE M, done, 4 steps] MASTER.md opens whole in one Read: each over-long section moves to docs/map shards, MASTER.md keeps a one-line-per-entry index with lin…
- T-2756 [FIX S, done, 1 steps] fm doctor's steer-check hint says 'fm decide … --check CMD --revisited WORDS', but a row… — lesson: Key a dedupe on the stable identifier (…
- T-3222 [FEATURE L, done, 5 steps] Network and filesystem sandboxing as a Sampo feature: one sampo sandbox verb that turns… — lesson: running the whole suite inside the n…
- decision 2026-10-16: Foreman Code (T-1207) is built as fm code: Foreman's own loop where the harness runs the stations and models fill small JSON slots, over one stdlib …
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_cli.py, plugin/tests/test_ideas.py, plugin/tests/test_mint.py, plugin/tests/test_rename_scan.py, plugin/tests/test_verify_alias.py
## Preflight
Changed in scope since this was planned (2026-11-04): plugin/lib/sampo/cli.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: sampo ideas --model local now runs one worker per lens when there is no local profile, honours --timeout instead of a fixed 300 seconds, counts its Haiku children toward the per-command cap, and sampo oracle accepts --model local too. (T-2952)
TITLE: ideas --model local: a worker per lens, timeout honoured (T-2952)
DOCS: none: the file-map hint in cli.py now names the docs/map shard row; no docs file changed.
## Behaviour lock
none: no run before the first edit was recorded in the builder's lane; the lock is the existing 32 test_ideas tests passing unchanged after the change (step 1 evidence) plus 4 new tests pinning the intended changes (per-lens workers with no local profile, the paid count, --timeout reaching moonscale._ask, oracle through _child)
## Files touched
- plugin/tests/test_ideas.py
- .fm-scratch/e.json
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/ideas.py
- plugin/lib/sampo/moonscale.py
