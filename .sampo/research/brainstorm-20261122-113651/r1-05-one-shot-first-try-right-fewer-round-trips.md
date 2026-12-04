# Brainstorm — lens: one-shot: first try right, fewer round trips

- **Validate plan-gate fields with a schema before any model gate** — FIX — 5 — S — low — category: plan gate
  Why: plan-gate retries cost 3-4 refused rounds per M plan for missing confidence wording, Undo lines and rival reads; a deterministic parser should fail fast with the missing field names.
  Done when: 20 consecutive M plans pass plan-gate first try, with zero model refusals citing missing required fields.

- **Return a machine-applied fix patch with every refusal** — FEATURE — 5 — M — med — category: refusal patch
  Why: plan refusals, guard false denials such as awk `>`, and close-field typos each force a model or hand round trip; the refusal should include the exact patch, command, or field edit that clears it.
  Done when: 30 replayed historical refusals clear on the next gate after applying only the returned patch/command, with no LLM turns.

- **Generate close fields from lane evidence, not prose** — FIX — 5 — S — low — category: close fields
  Why: a typo in a close field (WWHY-NOT-CAUGHT) fell to hand close; land summaries miscounted trains; closes should be computed from commit trailers, test exits and merge receipts.
  Done when: 50 consecutive closes have zero hand closes from close-field typos and the summary lane count matches the train count.

- **Give every lane an isolated test sandbox by default** — FIX — 5 — M — med — category: test sandbox
  Why: one flaky class sharing `~/.cache/sampo/cargo-target` parked 16 lanes and made blame search park every lane; isolated target dirs and env prevent cross-checkout contamination before it costs a round trip.
  Done when: the shared cargo flake cannot park more than the lane that caused it across 20 replayed train runs.

- **Rehearse the merge train on a shadow clone before applying** — FIX — 5 — M — med — category: merge rehearsal
  Why: a WIP merge committed conflict markers into cli.py, causing a SyntaxError and 77 red test classes; a shadow rehearsal can catch markers, syntax, smoke failures and undo failure before real merge.
  Done when: a synthetic train containing conflict markers or syntax errors is blocked pre-merge and rollback restores the clone in under 60 seconds.

- **Preflight the full lane contract before the first model edit** — FEATURE — 4 — M — low — category: preflight
  Why: builders repeatedly return after review with avoidable issues: unrun shape tests, bad test command, disk cap, conflict lease, missing card; one batched red/green bundle makes the first edit the only edit.
  Done when: 20 lanes start with zero post-plan refusals and no unexpected red from tests the lane did not preflight.

- **Give builders a no-ask pack mined from recent steers** — FEATURE — 4 — M — med — category: no-ask pack
  Why: the user's words repeatedly correct the same gaps (test command from profile, local models, trigger budgets, kill-guard safety); a brief appendix answers the likely next questions so builders do not ask or repeat mistakes.
  Done when: builders make fewer than 10% of the context reads previously needed for those steer classes, and no new ask repeats a steer from the last 30 days.

- **Run a reviewer-shadow self-audit before sending to review** — FEATURE — 4 — M — med — category: reviewer shadow
  Why: security fixes needed 2-4 rounds because reviewers repeatedly catch the same classes; a rubric built from past review findings lets the builder attach evidence for each likely objection in the first submission. (wild)
  Done when: 10 security tasks require at most one review round and the shadow rubric hits the top five historical objections in at least 80% of them.

- **Split hot-file tasks by co-change ownership at plan time** — FEATURE — 4 — L — med — category: hot files
  Why: 11+ lanes parked on conflicts in cli.py, train.py, lanes.py, core.py and MASTER.md; a co-change graph can divide scopes or serialize hot modules before parallel lanes collide.
  Done when: conflict parks drop by 75% and no two active lanes claim the same hot module without a lease.

- **Compile user one-liners into complete lane specs** — FEATURE — 5 — L — high — category: prompt compiler
  Why: the user's own words say they expect “if I ask you to do something, you should be able to do it without me running a command”; a prompt compiler should extract acceptance, verify, scope, budget, cards and guard grant before any manual command. (wild; assumption: routine tasks can be safely scoped from one line)
  Done when: 10 routine one-line tasks create and land end-to-end without the user running any sampo command.

- **Gate releases on first-try replay with no history** — CLEAN — 4 — M — med — category: first-try replay
  Why: one-shot means a fresh builder should not need round trips; replaying landed tasks from the brief alone catches hidden dependencies on session context, unspoken state or hand fixes. (wild; assumption: replayed tasks are representative)
  Done when: 100% of the last 100 replayed tasks pass their verify command on first attempt without a second review or fix round.

- **Cache guard verdicts by command AST and tree hash** — PERFORMANCE — 4 — M — med — category: guard cache
  Why: 368 slow PreToolUse hooks and 73 timeouts under load skip useful notes; equivalent commands with the same tree state should not re-pay the guard cost or re-trigger false denials.
  Done when: p95 PreToolUse latency stays under 200 ms under the recorded load profile and 100 replayed equivalent commands hit cache.

Next question: Given that plan-gate rework and accept audit texts are the largest round-trip chores, which other chore should we instrument for context re-reads next?
Next question: Should the close gate read the shadow-rehearsal receipt, commit trailers, or test exits as the single source of truth for red and done?
