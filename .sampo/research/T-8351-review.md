# T-8351 final review (fm-reviewer, pass 1 on the batch diff)

Verdict: changes needed. Bypasses confirmed by code trace, not by running tests.

- intent MEDIUM: AC3 runs test_lanepilot_trigger, which contains none of the new classes. Decision: keep the user's verify, record `test_lanes -k InterpreterCache -k ReproOutsideWorktree` as evidence.
- adversary HIGH: XDG_CACHE_HOME + bare names ('claude-ops', 't3207_repro.py') joined at run time allowed. FIXED: an interpreter write naming XDG_* or user_*_dir is refused in a confined session (fail closed). Test: ReviewBypasses (python and node).
- adversary MEDIUM: open(p, m) with a variable mode bypassed the gate. FIXED: _CONFINED_WRITE_API gets a variable-mode alternative. Test: ReviewBypasses.
- maintainer LOW: the [^\n]* span can refuse a read of a sibling path on a line with a write-mode string. ACCEPTED (fail closed; bounding the span would let deeper nesting through). Recorded as a decision.
- edge, operator: clean beyond the XDG case; the added alternative runs once per confined Bash command (cost unmeasured).

Known and not in scope: shell mkdir is not confined (T-10025).
