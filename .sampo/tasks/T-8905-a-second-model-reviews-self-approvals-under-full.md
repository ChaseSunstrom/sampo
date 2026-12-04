---
id: T-8905
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:22Z
updated: 2026-12-03T06:19:16Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
---
# A second model reviews self-approvals under full autonomy
## Raw request
> FEATURE: A second model reviews self-approvals under full autonomy
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Rival: Codex's agent-reviewed approvals. Under full autonomy core.py:7214 and :7986 self-approve L plans with no independent look. A cheap reviewer model reads the plan and either approves with a logged reason or holds it for the lead. @plugin/lib/sampo/core.py
> DONE-WHEN: a full-autonomy L plan gets a logged second-model verdict before approved=true, and a refusal holds it :: python3 plugin/tests/run.py test_hooks -k plan_second_review
## Interpretation
Reading 1 (chosen): under full autonomy an L plan proceeds with no independent look (core.needs_approval returns False for full), so `sampo task plan` runs the existing second-model plan read (second.plan, cheap model, saved as the Plan review section plus a plan_review event) on an L plan with no review yet, and a refusal verdict (rethink, or revise with a HIGH objection) sets meta plan_hold so needs_approval is True until the lead sets approved=true or re-plans. Reading 2 (ruled out): a new reviewer module or a full-plan rewrite pass, because second.plan, its verdict parsing and the Plan review section already exist and only the full-autonomy gate is missing. The cited core.py:7214 and :7986 lines are stale: full self-approval is the `and autonomy != "full"` clause in needs_approval (core.py ~7616).
## Assumptions (confidence)
## Acceptance criteria
- [ ] a full-autonomy L plan gets a Plan review section and a plan_review event with a verdict before it can run — verify with `python3 plugin/tests/run.py test_hooks -k plan_second_review_logs`
- [ ] a refusing verdict (rethink, or revise with a HIGH objection) holds the plan: needs_approval is True and `sampo task set ID approved=true` releases it; a proceed verdict, an M plan and standard autonomy are unchanged — verify with `python3 plugin/tests/run.py test_hooks -k plan_second_review_holds`
## Non-goals
## Approach (options → choice → why)
Option 1: new helper second.full_gate(p, b) called after the plan is saved in cli.py (both the --file path ~5725 and the single-call path ~5580); it runs second.plan(model haiku) when tier is L, autonomy is full, not approved and no Plan review, and sets meta plan_hold on a refusal; needs_approval gains a clause so a held L plan waits even in full. likely outcome: about 60 lines in 3 files, one extra cheap call per L plan. Option 2: use-what-exists: only tell the lead to run `sampo second plan` (the Next line at core.py ~10503 already does for non-approved L plans). likely outcome: the lead can skip it, so full-autonomy plans still run unreviewed; this is today's behaviour. Option 3: do-less: gate needs_approval on a saved Plan review verdict without running the review. fails if: nothing runs the review under full autonomy, so every L plan deadlocks. Option 4: run the review inside needs_approval itself. fails if: needs_approval is a pure predicate called per brief by lanes.py, risk.py and plan_gaps, so a model call there would be slow and re-fire. Choice 1 (75%): the review runs once at plan time where the plan is written, the verdict is logged by second.plan's existing plan_review event, and the hold is plain meta read by the existing needs_approval callers (plan_gaps, lanes start gate), so every gate refuses a held plan without new code in them.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Tests first in plugin/tests/test_hooks.py: a class PlanSecondReview(HookCase) with a stub `claude` on PATH as in test_deliberation.py (STUB printing objections and a Verdict line), cases test_plan_second_review_logs (full autonomy, L plan via `sampo task plan --file`: Plan review section and plan_review event exist) and test_plan_second_review_holds (rethink and revise-with-HIGH hold, proceed does not, approved=true releases, M and standard untouched); both red today  <- CURRENT
2. [ ] In plugin/lib/sampo/second.py add full_gate(p, b, model="haiku"): skip unless at_least(b.tier, "L"), c.effective_autonomy(p) == "full", no approved and no Plan review section; call plan(); on a child error or missing verdict log it and proceed (an unattended run must not stall on a flaky model); on rethink or a HIGH objection with revise, cli.mutate meta plan_hold=<verdict line>; clear plan_hold on a fresh review that proceeds
3. [ ] In plugin/lib/sampo/core.py needs_approval add: an L brief with meta plan_hold and no approved key returns True whatever the autonomy (after the approved check, before the final return); name the hold in plan_gaps' approval message (core.py ~8376) so the refusal says why and how to release it
4. [ ] In plugin/lib/sampo/cli.py call second.full_gate after each plan write (the --file path after c.regen_views, and the single-call path after mutate), a re-plan resetting the review so the hold re-evaluates; note one line of output when held
5. [ ] Run both criteria, then python3 plugin/tests/run.py test_deliberation test_second test_core for regressions, and `sampo check --affected`
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooks -k plan_second_review_logs` → ✗ exit 1 · run.py: no test matches test_hooks with -k plan_second_review_logs [ran] [world c30dcdb9a4] (2026-12-03T06:19:16Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k plan_second_review_holds` → ✗ exit 1 · run.py: no test matches test_hooks with -k plan_second_review_holds [ran] [world c30dcdb9a4] (2026-12-03T06:19:16Z)
## Log
- 2026-11-30T16:44:22Z created
## Follow-ups captured
