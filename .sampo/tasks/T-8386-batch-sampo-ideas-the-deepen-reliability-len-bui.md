---
id: T-8386
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/ideas.py, plugin/tests/test_ideas.py, plugin/lib/sampo/setup.py, plugin/lib/sampo/auditrun.py, plugin/agents/fm-debugger.md, plugin/agents/fm-recon.md, plugin/tests/test_setup.py, plugin/tests/test_audit_run.py]
depends_on: []
source: user
created: 2026-11-29T23:27:14Z
updated: 2026-12-02T13:29:33Z
asked: derived
batch: [T-7078, T-7434, T-8147]
inferred_deps: [T-6161]
inferred_why: T-6161: named in its request
---
# Batch: Sampo ideas: the deepen reliability len…; Builders keep Grep and Glob where Grep …; FIX: fm-debugger and fm-reco…
## Raw request
> T-7078: FIX: sampo ideas: the deepen reliability lens (round 3) failed 'no ideas in the required format' though the reply had idea lines (brainstorm-20261126-201208; 1 of 6 lens calls lost). Check the parser against the reply and keep the lens's ideas.
> T-7434: Builders keep Grep and Glob where Grep is absent: the 161 failed Grep calls of T-6161 came from builder lanes; fm-builder and the audit lens should get the same install-time list rule (T-6161 follow-up)
> T-8147: FIX: fm-debugger and fm-recon lose Grep and Glob where this Claude Code has no Grep, with no Bash search in their place: give them the same search fallback the reviewer and scout get (T-6161 review, intent lens)
## Interpretation
Reading 1: do T-7078, T-7434, T-8147 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8386. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7078: a deepen-lens reply that has idea lines parses into ideas and is not reported as no ideas in the required format — verify with `python3 plugin/tests/run.py test_ideas -k DeepenLensKeepsIdeas`
- [ ] T-7434 and T-8147: fm-debugger and fm-recon get the same Bash search fallback as fm-reviewer and fm-scout when Grep is absent — verify with `python3 plugin/tests/run.py test_setup -k DebuggerReconSearchFallback`
- [ ] T-7434, T-7064 and T-7689: the audit reviewer child and the builder keep a search tool when Grep is absent, and Grep stays in the list when it is present — verify with `python3 plugin/tests/run.py test_audit_run -k AuditReviewerSearchFallback`
## Non-goals
## Approach (options → choice → why)
Batch of three FIX members on the search tools and the ideas parser: the deepen lens parser (T-7078), and the Grep and Glob fallback for the builder and audit lenses and for fm-debugger and fm-recon (T-7434, T-8147). T-7064 and T-7689 in batch T-8384 describe the same setup.py and auditrun.py fallback, so this plan owns that fix and covers them too. One plan, one commit; each member keeps its own criterion and its failing test first. 1. Fix each member where it sits: the parser in plugin/lib/sampo/ideas.py (the 'no ideas in the required format' branch at line 1160) must read idea lines from a reply that has them; the install-time tool list in plugin/lib/sampo/setup.py (SEARCH_AGENTS and the search-offered check, lines 345, 461, 511) must give fm-debugger and fm-recon the same Bash fallback as fm-reviewer and fm-scout; the audit lens child tool list in plugin/lib/sampo/auditrun.py (lines 167, 181) must get the same rule when Grep is absent. fails if: a Claude Code with Grep gets a changed tool list. 2. Option 2: change only the parser's fallback and leave the agent and audit tool lists for their own task. Likely outcome: the ideas fix ships alone. fails if: the builder lane still lacks search on a Claude Code without Grep. 3. Option 3: write one shared search-fallback helper in setup.py and call it from auditrun.py. Likely outcome: one rule for every lens and agent. fails if: the helper changes the tool list when Grep is present. 4. Use what exists: reuse the existing SEARCH_AGENTS rule and the _search_offered check in setup.py, and the existing parser path in ideas.py, rather than new code paths. Likely outcome: each fix is a few lines. fails if: an existing SEARCH_AGENTS test's expected list changes without its own test change. 5. Do less: fix the parser (T-7078) and the fm-debugger and fm-recon fallback (T-8147), and leave the audit and builder rules (T-7434, T-7064, T-7689) to a follow-up. Likely outcome: a smaller diff, and those members stay open. Choice 4 (70%):the setup.py and auditrun.py rules already exist and only need the same fallback applied, so reusing them keeps the diff small and covers all four Grep and Glob members in one pass. Option 5 is the fallback if the audit lens rule proves larger than a few lines. Capture is not allowed in this planning run, so any split is left to the lead. Confidence in the chosen option: 70 percent; the main risk is a member's code path being larger than its line estimate, which option 5 covers.
## Risks and rollback
Blast radius: setup.py decides the tool list every installed agent gets, so a wrong rule removes search from agents on every Claude Code; auditrun.py gives the audit reviewers their tools on every audit. ideas.py parses the sampo ideas reply; a looser parser admits malformed ideas. Rollback: revert the batch merge commit; no state migration.
## Execution prompt
## Steps
1. [ ] For each member, read the cited code and say live or stale in the brief; write each failing test first in its module (plugin/tests/test_ideas.py, plugin/tests/test_setup.py, plugin/tests/test_audit_run.py) and run its -k command; each must fail for the stated reason.  <- CURRENT
2. [ ] Fix the parser (plugin/lib/sampo/ideas.py:1160), the install-time tool rule (plugin/lib/sampo/setup.py:345, 461, 511) and the audit lens tool list (plugin/lib/sampo/auditrun.py:167, 181); run each -k command.
3. [ ] Full gates and one review run once at close, not per step.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:27:14Z created
- 2026-12-01T03:37:12Z set scope=['plugin/lib/sampo/ideas.py', 'plugin/tests/test_ideas.py', 'plugin/lib/sampo/setup.py', 'plugin/lib/sampo/auditrun.py', 'plugin/agents/fm-debugger.md', 'plugin/agents/fm-recon.md']
- 2026-12-01T03:37:13Z set scope=['plugin/lib/sampo/ideas.py', 'plugin/tests/test_ideas.py', 'plugin/lib/sampo/setup.py', 'plugin/lib/sampo/auditrun.py', 'plugin/agents/fm-debugger.md', 'plugin/agents/fm-recon.md', 'plugin/tests/test_setup.py', 'plugin/tests/test_audit_run.py']
## Follow-ups captured
- [ ] FIX: the builder's HEADLESS/PILOT_LANE/FOREMAN_DRIVE_TASK markers reach other child_env callers too (ideas.py child_env() at 503 and 602, session._child_env): drop them as the judge now does (T-6861) (f-82c6fa47 discovered)
