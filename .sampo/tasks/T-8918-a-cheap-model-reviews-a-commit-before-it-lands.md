---
id: T-8918
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:23Z
updated: 2026-12-03T06:43:45Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
---
# A cheap model reviews a commit before it lands
## Raw request
> FEATURE: A cheap model reviews a commit before it lands
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Rival: commit review gates. sampo check gates commits on tests only (MASTER.md:402). An opt-in Haiku review of the staged diff for the classes tests miss (secrets, dead code, debug prints), findings as captures.
> DONE-WHEN: with the switch on, a commit with a debug print gets one finding and a clean one gets none :: python3 plugin/tests/run.py test_hooks -k commit_review
## Interpretation
Reading 1 (chosen): an opt-in switch (SAMPO_COMMIT_REVIEW=on, default off); after a Bash `git commit` succeeds, the PostToolUse hook has a cheap Haiku read the commit's diff for the classes tests miss (secrets, debug prints, dead code) and file each finding as a capture; a clean commit files nothing. Reading 2 (ruled out): block the commit until the review passes (a PreToolUse gate on staged changes) because a model advisory must never gate a commit (speed standing, spawn.py: a model advises) and the done-when only asks for findings, not refusals.
## Assumptions (confidence)
## Acceptance criteria
- [ ] with SAMPO_COMMIT_REVIEW on, a commit whose diff adds a debug print files exactly one capture and a clean commit files none; with the switch off nothing runs — verify with `python3 plugin/tests/run.py test_hooks -k commit_review`
- [ ] the PostToolUse hook on a git commit Bash call starts the review only when the switch is on, and a review that errors or times out files nothing and never fails the commit — verify with `python3 plugin/tests/run.py test_hooks -k commit_review_hook`
## Non-goals
## Approach (options → choice → why)
Option 1: new module plugin/lib/sampo/commitreview.py (enabled(), diff_of(root, sha), prompt(), ask() through one hardened `claude -p --model haiku` call like lanepilot's judge, parse() of `FINDING: path:line text` lines, review(p, root, sha) filing each through eco.capture_once with trigger commit_review and a key of file+text for dedupe); hooks.py PostToolUse Bash calls it beside the T-9351 bus.post_commit block when bus.GIT_COMMIT matches; likely outcome: small, testable offline with an injected ask. Option 2: use-what-exists: reuse the audit lens machinery (auditrun/`sampo audit run`); likely outcome: heavy, per-task not per-commit, needs a brief and a lane, so it does not fit a plain commit. Option 3: do-less: a regex scan for print(/console.log/secret patterns with no model; fails if the done-when needs a model verdict (the request names a cheap model) and misses dead code. Option 4: PreToolUse review of the staged diff that blocks the commit; fails if the model is slow or wrong, since it would stall every commit on the hook path. Choice 1 (80%): the PostToolUse hook is already the commit seam (hooks.py near line 8021 plus bus.GIT_COMMIT); the model call stays injectable (SAMPO_COMMIT_REVIEW_CMD, a command that reads the prompt on stdin and prints the reply) so the test needs no network; run the real call detached (Popen start_new_session of `python3 -m sampo.commitreview ROOT SHA`) so the hook adds no wait, and the test calls review() directly.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests in plugin/tests/test_hooks.py named test_commit_review_*: a temp repo commit adding print('DEBUG x') with a stub SAMPO_COMMIT_REVIEW_CMD replying one FINDING line gives one capture (source discovered, trigger commit_review); a clean commit with a stub replying NONE gives none; switch off gives none and never starts the model command; the PostToolUse hook on a `git commit` Bash payload starts the review only when the switch is on.  <- CURRENT
2. [ ] Add plugin/lib/sampo/commitreview.py: enabled(), diff_of(root, sha) (git show, capped at about 40 KB and redacted by c.redact), prompt() that treats the diff as data, ask() (the stub command when set, else one hardened read-only `claude -p --model haiku --max-budget-usd` call, no tools, timeout 90 s), parse(), review(p, root, sha) filing via eco.capture_once with a dedupe key of file plus finding, and a __main__ entry for the detached run.
3. [ ] Wire it in plugin/lib/sampo/hooks.py PostToolUse Bash next to the bus.GIT_COMMIT block: when commitreview.enabled() and the commit matched, start the detached review of HEAD, wrapped in try/except log_error so a failure never touches the commit; add the one-line switch note to MASTER.md section on hooks and the CHANGELOG, then run the criterion and `sampo check --affected`.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooks -k commit_review` → ✗ exit 1 · run.py: no test matches test_hooks with -k commit_review [ran] [world c30dcdb9a4] (2026-12-03T06:43:45Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k commit_review_hook` → ✗ exit 1 · run.py: no test matches test_hooks with -k commit_review_hook [ran] [world c30dcdb9a4] (2026-12-03T06:43:45Z)
## Log
- 2026-11-30T16:44:23Z created
## Follow-ups captured
