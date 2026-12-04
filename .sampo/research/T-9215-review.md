# T-9215 audit (fm-reviewer pass on the diff before the symlink fix)

Verdict: changes needed.
- intent: T-3149 had "no hunk" (rebutted: the fix is runcover._own_index; reuse and hook-change rerun measured). T-3646 bench -I env (rebutted: bench._env keeps RUNPY_COVER). Untraced '*' sources for PreToolUse, AuditPrep, BoardVerbs, GenesisScorecard, Examples, and unchecked classes test_docs, test_lanes, ImportAudit: skipped, follow-up. Playbook test checks env only, not recorded reads: skipped.
- adversary: _inside is lexical, so a link outside the repo into it skipped the record. CONFIRMED with a red test; fixed (realpath in _own_index).
- edge: playbooks _run docstring said PATH only; fixed.
- docs: _own_index docstring said scratch repo for the product call; fixed.
