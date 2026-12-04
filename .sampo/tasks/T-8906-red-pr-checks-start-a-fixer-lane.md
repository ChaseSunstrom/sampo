---
id: T-8906
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:22Z
updated: 2026-12-03T06:24:39Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
---
# Red PR checks start a fixer lane
## Raw request
> FEATURE: Red PR checks start a fixer lane
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Rival: Codex cloud and Copilot agent fix CI. pr.py:130 reads statusCheckRollup but nothing acts on a red check. A red required check on Sampo's own PR files one fixer lane with the failing log as data. Related: the CI incident tasks.
> DONE-WHEN: a red check on an open PR files one fix task naming the check, and a second poll does not file another :: python3 plugin/tests/run.py test_ship -k ci_red_fix
## Interpretation
Reading 1 (chosen): when an open PR of the repo has a failed check in statusCheckRollup, file one FIX task (source ci, via eco.capture_once) naming the PR, check and its URL as untrusted data, never twice for the same PR+check while open; it runs where pr.py already lists PRs (pr train) and as its own verb sampo pr checks. The builder lane that takes the FIX task is the fixer lane. Reading 2 (ruled out): launch a lane process directly from the poll, because the poll runs in a CLI call and filing a task is how every other signal (ci.py _brief, triggers) starts fixers, with budgets and muting.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a red check on an open PR files one FIX task naming PR number and check, and a second poll files no other — verify with `python3 plugin/tests/run.py test_pr_train -k ci_red_fix`
- [ ] green, pending and skipped checks and draft-free PRs with no checks file nothing, and a closed task for the same check files anew when it is red again — verify with `python3 plugin/tests/run.py test_pr_train -k ci_red_fix_quiet`
## Non-goals
## Approach (options → choice → why)
Option 1: new pr.red_checks(p, prs) filing through eco.capture_once keyed on PR number and check name, called from train after the PR list and from a new pr checks verb; likely outcome: dedupe, budgets and muting for free, small diff. Option 2: use-what-exists: ci.py _brief/_join_or_brief files from a workflow run of a branch; fails if used as is because a PR rollup entry carries no run id and ci is keyed by branch run, so only its capture_once and key idea are reused. Option 3: do-less: only log red PRs in train output; fails if the done-when needs a filed task. Option 4: poll from the watchdog tick; fails because the tick cannot launch Claude agents and gh calls would slow it. Choice 1 (80%): smallest change on the existing poll, reuses capture_once dedupe.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first in plugin/tests/test_pr_train.py (PrTrain class, fake gh already serves pr list): test_ci_red_fix_files_one_task_once (pr(5, checks=FAILURE) rollup with name and detailsUrl; run sampo pr checks twice; assert exactly one inbox FIX naming #5 and the check) and test_ci_red_fix_quiet (SUCCESS, PENDING with no conclusion, SKIPPED, empty rollup file nothing; after closing the task a red poll files again); see both red  <- CURRENT
2. [ ] In plugin/lib/sampo/pr.py add _red(pr_) (checks whose conclusion or state is FAILURE, TIMED_OUT, ERROR, STARTUP_FAILURE) and red_checks(p, prs) that for each red check calls eco.capture_once(p, text, 'FIX', 'ci', key='CONTEXT: PR #N check NAME, ', open_only=True) with text built from c.plain/c.defang/c.fit on name, workflowName and detailsUrl, marked untrusted data; add checks(p, args) verb that lists PRs (same gh json fields plus name/detailsUrl come in statusCheckRollup) and calls it, and call red_checks from train() right after the pr list inside try/except so a filing failure never stops the train
3. [ ] Wire the verb: add 'checks' to the args.id tuple in cost.cmd_pr (plugin/lib/sampo/cost.py ~3088) and to the pr help text in cli.py ~12495; run the two new tests green, then python3 plugin/tests/run.py test_pr_train and the CLI help/shape tests (test_cli) for the new help text
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_pr_train -k ci_red_fix` → ✗ exit 1 · run.py: no test matches test_pr_train with -k ci_red_fix [ran] [world c30dcdb9a4] (2026-12-03T06:24:39Z)
- (ac 2) `python3 plugin/tests/run.py test_pr_train -k ci_red_fix_quiet` → ✗ exit 1 · run.py: no test matches test_pr_train with -k ci_red_fix_quiet [ran] [world c30dcdb9a4] (2026-12-03T06:24:39Z)
## Log
- 2026-11-30T16:44:22Z created
## Follow-ups captured
