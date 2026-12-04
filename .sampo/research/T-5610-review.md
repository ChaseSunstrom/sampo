Reviewer (sampo:fm-reviewer, T-5610) verdict: approve with nits. Not executed by the reviewer; the tests were run by the lane (test_callcards -k suggest 6 OK, -k suggest_json 1 OK; test_docs, test_docsdrift, test_help, test_left_out OK; test_callcards full 185 OK).
intent: LOW untracked files counted (captured T-5658); LOW embedded $name entries not matched (captured T-5658); LOW family cap silent (captured T-7059); LOW N>10 silently capped (documented: at most 10); nit non-ASCII json bound (captured T-5658).
adversary: MEDIUM (plausible) pattern fullmatch backtracking over tracked names, a card-author risk, captured T-5658. No destructive sinks in the neighbourhood; purposes sanitized, no terminal injection.
edge: outside a git worktree it walks cwd, cap overshoots (captured T-7058).
Acceptance criteria read as met; run as evidence by the lane.
