Review of T-7447 (fm-reviewer pass, lenses: intent, adversary, operator; edge and maintainer not run by the reviewer)

Verdict: changes needed (process findings); the contract wording passes its check.

## intent
- MEDIUM plugin/tests/test_close_fields_trailer.py:259: the `sampo lease drop` assertion was uncommitted at review time. Fix: commit it with the close (done in finish).
- MEDIUM CHANGELOG.md:9-14: the lane branch carries other tasks' merged work (foreman/build merges, T-6158, T-7467); 38 of 40 files serve no step. Decision: not reset (history is real; the lane train lands merges). Recorded via sampo decide.
- LOW plugin/agents/fm-builder.md:818: `sampo lease take` removed from the builder contract; fm-fixer.md:17, fm-resolver.md:17, fm-reproducer.md:26 still name it. test_builder.py:254 pins the T-6158 removal on purpose (edits take leases themselves). Out of scope for this builder contract; captured as a follow-up.

## adversary
- ok for T-7447's own hunk (one assertion, no subprocess, env, path or kill code).

## operator
- ok. The contract already carries the drop line; no added runtime cost.

## Acceptance criteria
- ContractAsksForTrailers passes: `python3 plugin/tests/run.py test_close_fields_trailer -k ContractAsksForTrailers` → OK (exit 0). Whole module: 16 tests OK (exit 0).

## Not checked
- The full branch diff (other tasks' hunks), edge and maintainer lenses.
