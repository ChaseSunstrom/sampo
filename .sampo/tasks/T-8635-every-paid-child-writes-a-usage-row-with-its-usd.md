---
id: T-8635
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T06:04:50Z
updated: 2026-12-03T06:22:59Z
asked: verbatim
inferred_deps: [T-5731, T-5960]
inferred_why: T-5731: named in its request; T-5960: named in its request
builder: 2026-12-03T06:22:59Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Every paid child writes a usage row with its USD: builders, fixers, the lead, research,…
## Raw request
> FIX: Every paid child writes a usage row with its USD: builders, fixers, the lead, research, cards and moons, not only reviews
>   USD is recorded only on review_cost and pilot_fix rows (USD 615.54 since 2026-11-22); builders, fixers, the lead's turns, research runs, card writers and moon runs record no cost, so the 1/10-of-plain-Claude-Code target cannot be measured per task.
>   Cause: only auditrun.py and the pilot's fix path parse the child's usage block; lane brief, headless builders, sampo ideas, card and moon runners discard it.
>   Fix: one shared helper that reads a claude -p result's usage and total_cost_usd and writes a usage row (task, role, model, tokens in/out/cache-read/cache-write, USD); call it from every child launcher; a per-task cost view sums them; record whether cache reads bill.
>   Overlaps: T-5767 (review-tokens criterion) T-5731 T-5960.
> CONTEXT: The user asked on 2026-11-29: "And not just failures, but everything, why things took so long, weren't caught, or done quicker, and for cheaper, etc." Mined: the ledger since 2026-11-22 for time (where task hours go), cost (every recorded USD row), escapes (defects a later task found) and rework (repeat rounds, refusals, edits after start). Classes already covered by open tasks got data notes there; the items below are the classes no open task covers. Fix the class, not the instance.
> DONE-WHEN: a stubbed builder, fixer, research and card child each leave one usage row with USD, and sampo cost per task sums them :: python3 plugin/tests/run.py test_cost test_cost_sources
## Interpretation
Reading 1 (chosen): the spend ledger (state/spend.jsonl, budget.record) already gets a USD row from run_children, ideas' single child, the pilot fix and judge, and `sampo run`, but the rows carry no structured task, role, model or token split, and nothing sums them per task; so add one helper that reads a claude -p envelope (total_cost_usd and usage) into a row with task, role, model and the four token kinds, call it from those launchers, and show a per-task sum in `sampo cost`. Reading 2 (ruled out): a second new ledger beside spend.jsonl or a rewrite of per_lane's transcript pricing, because the ledger and the choke points exist, and per_lane stays as the transcript view.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A stubbed claude -p envelope through budget.record_child leaves one spend row holding task, role, model, the four token kinds and USD, and a stubbed fixer, research, card-writer and builder (sampo run) child each leave one such row — verify with `python3 plugin/tests/run.py test_cost -k ChildUsage`
- [ ] sampo cost sums the rows per task and role (and says unpriced for a null USD) — verify with `python3 plugin/tests/run.py test_cost -k ChildUsageByTask`
- [ ] Each row records whether cache reads bill (cache_billed true when the envelope priced them in total_cost_usd, so no caller re-prices) and the cost view shows it, per the request's 'record whether cache reads bill' — verify with `python3 plugin/tests/run.py test_cost -k ChildUsageCacheBilled`
- [ ] Overlaps with T-5767, T-5731 and T-5960 stay untouched: review_cost events and per_lane's transcript pricing give the same numbers as before — verify with `python3 plugin/tests/run.py test_audit_run test_cost`
- [ ] Every launcher named in the cause (builder via sampo run, fixer, research, card writer) leaves a usage row, and the existing cost suites stay green — verify with `python3 plugin/tests/run.py test_cost test_cost_sources test_budget`
## Non-goals
## Approach (options → choice → why)
Option 1: extend budget.record with optional task, role, model and use{input,output,cache_read,cache_write} fields (old rows stay valid), add budget.record_child(feature, so, task, role, model, project) that parses the envelope, and thread task and role through ideas.child, ideas.run_children (research, ideas, card writers), lanepilot fix and judge, and serve run; add cost.task_spend(days) and a `Spend by task` block in `sampo cost`. likely outcome: one parser, six call sites, small diff, rows queryable by task. Option 2: use-what-exists: parse the task id out of each row's detail string and sum those. likely outcome: works for fix and run only, research and cards have no id in detail, tokens still missing. Option 3: do-less: only add the cost view over today's rows. fails if: builders, research and cards still show no USD per task, which is the request. Option 4: price every child from its Claude transcript like per_lane does. fails if: headless -p runs use --no-session-persistence so no transcript exists for them. Choice 1 (80%): reuses the ledger and the existing choke points, backward compatible, and the envelope already holds the exact billed USD including cache reads (record that in the docs line: total_cost_usd already bills cache reads at the cache-read rate, so USD is never recomputed).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Add class ChildUsage and ChildUsageByTask to plugin/tests/test_cost.py first: stub envelopes (result, total_cost_usd, usage with cache_read_input_tokens and cache_creation_input_tokens) fed to budget.record_child, and stubbed launchers for ideas.child, ideas.run_children (research), lanepilot fix and judge, serve run; assert one row each with task, role, model, tokens, usd; see them red  <- CURRENT
2. [ ] In plugin/lib/sampo/budget.py: extend record/_record with optional task, role, model and use fields, add child_usage(so) (parse the last JSON line's usage and total_cost_usd, zeros when plain text, usd None when absent) and record_child(...); keep budget.result unchanged
3. [ ] Wire the call sites: ideas.child (~line 520) and ideas.run_children (~line 625, jobs take optional task and role; research.py _run passes role research), lanepilot.py ~2009 (role fixer) and ~2082 (role judge), serve.py ~3589 (role builder, task b.id); card writers go through ideas.child so pass role card
4. [ ] Add cost.task_spend(days) in plugin/lib/sampo/cost.py: sum budget.ledger rows by task and role, usd None counts as unpriced; print a `Spend by task` block in cmd_cost and include it in --json; one docs line on what the row holds and that total_cost_usd already bills cache reads
5. [ ] Run the three criteria commands, then sampo check --affected; fix reds
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cost -k ChildUsage` → ✗ exit 1 · run.py: no test matches test_cost with -k ChildUsage [ran] [world c30dcdb9a4] (2026-12-03T06:22:31Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k ChildUsageByTask` → ✗ exit 1 · run.py: no test matches test_cost with -k ChildUsageByTask [ran] [world c30dcdb9a4] (2026-12-03T06:22:31Z)
- (ac 3) `python3 plugin/tests/run.py test_cost -k ChildUsageCacheBilled` → ✗ exit 1 · run.py: no test matches test_cost with -k ChildUsageCacheBilled [ran] [world c30dcdb9a4] (2026-12-03T06:22:31Z)
- (ac 4) `python3 plugin/tests/run.py test_audit_run test_cost` → ✗ exit 124 (timed out after 554.138s) · run.py: joining 2 class(es) a run beside this one is running: test_audit_run.ReadsWhatItIsGiven, test_audit_run.TypedReply / timed out after 554.138s [ran] [world c30dcdb9a4] (2026-12-03T06:22:31Z)
- (ac 5) `python3 plugin/tests/run.py test_cost test_cost_sources test_budget` → ✗ exit 124 (timed out after 15.8027s) · timed out after 15.8027s [ran] [world c30dcdb9a4] (2026-12-03T06:22:31Z)
## Log
- 2026-11-30T06:04:50Z created
- 2026-11-30T06:40:58Z data: only USD 615.54 recorded since 2026-11-22 (reviews and pilot fixes); builders, fixers, the lead, research and cards record none (brainstorm T-8623)
- 2026-12-03T06:22:59Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8635.builder.md
## Follow-ups captured
