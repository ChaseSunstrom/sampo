---
id: T-5737
type: SECURITY
tier: L
status: blocked
priority: normal
scope: []
depends_on: [T-5584]
source: discovered
created: 2026-11-22T07:58:05Z
updated: 2026-12-03T12:48:34Z
---
# Exam gen's Claude author children (louhi.py near 2470, 2577 and 2770, via…
## Raw request
> SECURITY: exam gen's Claude author children (louhi.py near 2470, 2577 and 2770, via ideas.run_child) still call a Claude model with no claude-bench gate; T-5584 gated every other bench, eval and exam entry. Gate them at the entry before any setup, and extend T-5584's AST start-path scan to cover them.
## Interpretation
Reading 1: exam gen's Claude author children (louhi.py near 2470, 2577 and 2770 via ideas.run_child) and louhi's exam models run refuse a Claude profile unless the user turned claude_bench on (T-5584's gate), checked at the entry before any setup. T-5584's AST start-path scan covers them, and also catches calls through models.resolve plus chat for a Claude profile, not only literal claude -p argv. Reading 2: gate ideas.run_child globally. Chosen: Reading 1, plus the scan. ideas.run_child also serves sampo ideas brainstorms that the user does run, so a global gate would break them.
## Assumptions (confidence)
## Acceptance criteria
- [ ] exam gen with a Claude author and exam models run with a Claude profile refuse before setup with the switch off and run with it on — verify with `python3 plugin/tests/run.py test_claude_gate -k louhi`
- [ ] The scan finds every resolve/chat/claude-argv call in the bench family without a gate or an allowlisted reason — verify with `python3 plugin/tests/run.py test_claude_gate -k scan_resolve`
## Non-goals
## Approach (options → choice → why)
1) use what exists: models.claude_gate (T-5584) and its AST scan test. Outcome: the gate and scan exist. Fails because these entries don't call the gate, and the scan misses non-literal argv. 2) do less: document that exam gen spends Claude. Outcome: none. Fails the user's no-Claude-bench rule. 3) call claude_gate at exam gen's and exam models run's entries before any setup, when the resolved author or model profile is Claude. Extend the scan: every call site of models.resolve, chat, or a claude argv builder in bench, exam, louhi, smith, kalevala and night either has claude_gate in the same function or is on a reviewed allowlist with a reason. Outcome: no unguarded spend path, and new ones fail the test. Fails if the allowlist grows silently; each entry needs a reason line, and the test prints the list. Choice 3 (85%): closes the known paths and the class.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write red tests for the two louhi entries and the extended scan  <- CURRENT
2. [ ] Add claude_gate at both entries
3. [ ] Extend the AST scan and add the allowlist with reasons
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T07:58:05Z created
- 2026-11-22T08:22:14Z set depends_on=['T-5584']
- 2026-12-03T12:48:34Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
