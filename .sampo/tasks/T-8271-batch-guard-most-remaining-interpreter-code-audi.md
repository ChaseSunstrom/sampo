---
id: T-8271
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/fmguard.py, plugin/lib/sampo/auditrun.py, plugin/tests/test_guard_interp_leftovers.py, plugin/tests/test_audit_run.py, plugin/tests/test_guard_read_modes.py]
depends_on: []
source: discovered
created: 2026-11-29T23:24:58Z
updated: 2026-12-01T03:46:34Z
asked: derived
batch: [T-3562, T-7433]
inferred_deps: [T-3538, T-6161]
inferred_why: T-3538: named in its request; T-6161: named in its request
---
# Batch: Guard: most remaining interpreter-code-…; Audit lens children (claude -p) get sea…
## Raw request
> T-3562: guard: most remaining interpreter-code-driving-fm refusals after T-3538 come from a grep/rg pattern such as grep '^from sampo import' elsewhere in the same command (a search pattern is data, not code): treat quoted arguments of read-only search tools as data for this rule (T-3538 builder's replay, scratchpad T-3538/new.txt)
> T-7433: Audit lens children (claude -p) get search where Grep is absent: a guard rule for claude -p children that admits rg, grep and git read verbs, with rg --pre and flags refused, then a Bash grant in auditrun._reviewer_tools (T-6161 follow-up)
## Interpretation
Reading 1 (chosen): two members in one change. T-3562: the guard's interpreter-driving scan (fmguard.py _interpreter_writes at line 7396 calls _drives_fm at 5573 on the command text) reads a quoted search pattern such as grep '^from sampo import' as code; the fix is to treat quoted arguments of read-only search tools as data for that rule, as the heredoc bodies already are via _drop_data_heredocs. T-7433: a claude -p audit lens child (auditrun.py _reviewer_tools at line ~201, --tools Read,Grep,Glob) lacks Grep in some runs and falls back to a search command the guard refuses; the fix is a guard admit for rg, grep and git read verbs in that child (rg --pre and flags refused) plus the matching Bash grant. Reading 2: a full shell tokenizer for every interpreter check; ruled out, it is the wide rewrite T-3538 already declined.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3562: a quoted grep or rg pattern that names 'from sampo import' is data, while a real python -c import of Sampo modules is still refused — verify with `python3 plugin/tests/run.py -k search_pattern test_guard_interp_leftovers`
- [ ] T-7433: a claude -p audit child may run rg, grep and git read verbs, and rg --pre or --hostname-bin is refused — verify with `python3 plugin/tests/run.py -k audit_child_search test_guard_read_modes`
- [ ] T-7433: the audit reviewer's tool grant includes Bash only for those read verbs when Grep is absent — verify with `python3 plugin/tests/run.py -k reviewer_bash_grant test_audit_run`
## Non-goals
## Approach (options → choice → why)
1. use what exists: mask the quoted arguments of grep, egrep, fgrep, zgrep, rg, ag and git grep before the _drives_fm text match, and extend the child read verbs that the guard already tables (fmguard.py read table near line 8356 and the _PATTERN_FIRST set at line 1385); fails if: a real interpreter import hides inside a search argument that the shell then executes (for example a pattern passed through $(...)); likely outcome: green, because a masked argument is only masked when the command word is a search tool at top level. 2. rewrite _drives_fm as a shell tokenizer; fails if: the rewrite regresses the existing guard cases (test_guard_*.py run for minutes and the latency gate); likely outcome: a 1000-line change across fmguard for a one-rule bug. 3. do less: add the audit child a Grep replacement by MCP; fails if: the child runs with --strict-mcp-config and no MCP servers, so it cannot reach a search tool; likely outcome: the same refusal. Choice 1 (75%): the masking follows the pattern the guard already uses for heredoc bodies, and the admit list is one table; the MCP route is closed by the child's strict config, and the tokenizer is a rewrite T-3538 already declined.
## Risks and rollback
Masking too much lets a real fm import pass: the mask applies only to a quoted argument whose command word is a search tool at shell top level, and the positive control (python -c from sampo import ...) must still refuse. The child's Bash grant must name read verbs only; rg --pre and --hostname-bin run a program and stay refused. Rollback: revert the batch commit; both changes are additive rules with tests.
## Execution prompt
## Steps
1. [ ] T-3562 (red first): in plugin/tests/test_guard_interp_leftovers.py class Leftovers, add search_pattern tests: grep '^from sampo import' over a file must be allowed, and python3 -c 'from sampo import x' must still be refused (positive control). Run its -k line and confirm the first fails on trunk.  <- CURRENT
2. [ ] T-3562 fix: in plugin/lib/fmguard.py add a helper beside _drop_data_heredocs that masks the quoted arguments of a top-level search-tool command (grep, egrep, fgrep, zgrep, rg, ag, git grep) and apply it in _interpreter_writes before _drives_fm. Re-run the step-1 -k line; both must pass.
3. [ ] T-7433 (red first): in plugin/tests/test_guard_read_modes.py add audit_child_search tests: a child-mode rg, grep and git log/show/diff are admitted; rg --pre=cmd, rg --hostname-bin and grep with a pipe to a program are refused. Find the child read-mode gate in fmguard.py first (grep for the child or read-only mode) and run the -k line to see the red.
4. [ ] T-7433 wiring: make the child read-mode gate in fmguard.py admit those verbs, then in plugin/lib/sampo/auditrun.py _reviewer_tools grant Bash limited to them when Grep is absent; add reviewer_bash_grant to plugin/tests/test_audit_run.py class AuditRun asserting the --tools value and the disallowed list. Run the three -k lines, then the full gates once at close.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:24:58Z created
- 2026-12-01T03:46:34Z set scope=['plugin/lib/fmguard.py', 'plugin/lib/sampo/auditrun.py', 'plugin/tests/test_guard_interp_leftovers.py', 'plugin/tests/test_audit_run.py', 'plugin/tests/test_guard_read_modes.py']
## Follow-ups captured
