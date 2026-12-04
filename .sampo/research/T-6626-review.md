**Verdict: changes needed (one MEDIUM test defect, one MEDIUM claim-vs-code gap).** Nothing was executed; all findings come from reading the lane at commit 65fb60944.

## lens: intent
- MEDIUM — ~/.claude/foreman.lanes/T-6626/CHANGELOG.md:14 — The new entry says the guard "still refuses … a from-import of a writer", with no qualifier. The code refuses that only for a literal path, or when the context is unbriefed (fmguard.py:7207-7212). A briefed session passes a computed path. The test at plugin/tests/test_guard.py:1278 uses a literal absolute path, so it doesn't cover the gap. — Narrow the entry to "a literal path, or with no task active", or apply the level-2 refusal in briefed sessions too. — confidence medium (by reading, not run) — siblings: fmguard.py:7185, fmguard.py:7210

## lens: adversary
- MEDIUM — plugin/lib/fmguard.py:7210 — Same finding as the intent lens, seen as an attack: with a task focused, `from os import remove` plus `remove(os.environ['X'] + '/state/tasks.json')` reaches no refusal. `_quoted_paths` yields only the literal fragments and `_WRITE_API` does not match from-imports. Before this diff the same input also passed. — Refuse level-2 computed writes when briefed, or keep the wording honest. — confidence medium — siblings: fmguard.py:7185, fmguard.py:7208, fmguard.py:7184-7186 (os.makedirs, os.symlink and os.chmod are unconfined-blind, see Noticed)

Destructive sinks cleared: doctor.py:3542 `shutil.rmtree(d, ignore_errors=True)` runs only on `mkdtemp` paths that were set after creation, so a Mock, None or empty target cannot reach it. callcards.py:1601 `_guarded` fails closed. callcards.py:2087 redacts before truncating to 2000.

## lens: edge
- MEDIUM — plugin/tests/test_doctor.py (test_card_jail_self_test, no-Landlock branch) and plugin/lib/sampo/doctor.py:3547-3552 — On a host without Landlock, `prepare_jail` raises `OSError("Landlock isn't available")` at callcards.py:724, before the `try`. `check_jail_self_test` returns PASS with "not checked (Landlock isn't available): …". The test asserts the substring "not available", which that string does not contain, so AC11 fails on such hosts. — Assert "isn't available", or reword the detail to "not available". — confidence high — siblings: none found (grepped "not checked (" and "not available")

## Acceptance criteria
- AC1–AC5, AC7–AC10 (test_guard, test_plan, test_callcards): not verifiable from code; test bodies read and consistent with the diff, not run.
- AC6 (py-outline output ≤ 800 bytes): not verifiable, not run.
- AC11 (doctor jail self-test): met on Landlock hosts by reading; not met on no-Landlock hosts (finding above).

## Implicit decisions
- Doctor row is PASS ("not checked") when Landlock is absent, not a warning.
- `_guard_ctx` root defaults to the project root; card writes pass their own root.
- Computed-path and level-2 refusals apply only when unbriefed.
- Redaction runs before truncation in `pick`.

## Not checked
- Nothing executed (tools are read/grep only, and the lane was not run).
- `_text_form`, `_fill`, `_quoted_paths`, `classify_write`, the py-outline card.json text map.
- Hot-path cost: `_reach_level` adds an `ast.parse` per interpreter unit per Bash call; not measured, and the NUMBERS line in the context file is empty.

**Noticed:**
- Unconfined sessions skip the `_CONFINED_WRITE_API` list (fmguard.py:7184-7186), so `os.symlink`, `os.makedirs` and `os.chmod` into the state folder pass. This predates the diff; it needs its own task.
- Test/doctor string mismatch on no-Landlock hosts (see the edge finding).
