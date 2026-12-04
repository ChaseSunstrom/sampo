**Verdict: approve with nits.** The core change is correct and reads clean. `--audit`, a bad `--lens`, the red full check, the CHANGELOG line and the commit credential check now join the one list. The weak spots are that `--dry` is not as read-only as it claims, and the tests cover only one of the five newly collected lines. I had no shell, so I ran no tests. Everything below comes from reading the worktree at `~/.claude/foreman/.claude/worktrees/agent-a2a3bf69e6a9d67bd`.

## lens: intent
- MED — plugin/lib/sampo/cli.py:1717-1721, 2960-3061 — `--dry` is documented as "change nothing", but with `--commit` (or inside the task's lane, where `args.commit` is auto-set at line 1604) it calls `_commit_task(dry=True)`. That runs `git add -A -- files` on the real index and then `git reset -q -- files`. Scenario: a user has staged a task file, runs `sampo task finish T --dry`, and the reset unstages it. It can also take `index.lock` while another session's git runs. Fix: skip the credential probe under `--dry`, or probe a temporary index (`GIT_INDEX_FILE`). Confidence: high.
- LOW — plugin/lib/sampo/toolproof.py:249 (reached from cli.py:1711) — `toolproof.gaps` calls `c.log_event(...tool_proved...)` for every tool whose proof passes. So `--dry` writes a ledger line on a task that built a tool, which contradicts "no ledger line" (cli.py:1571, 2671). The dry test only checks a plain M fix. Fix: pass a read-only flag to `gaps`, or don't claim the guarantee. Confidence: high.
- LOW — cli.py:1622-1624 — `--dry --json` on a done task with a commit prints plain text, not a JSON array, so a JSON consumer breaks. Fix: print `[]` when `args.json`.
- LOW — cli.py:2640-2670 — The user asked only for "list every missing field in one refusal". `--dry`, `--json`, the kind taxonomy and per-row "fix" extraction are extra. They are reasonable but unrequested. The "one task refused 9 times" case from the logs is not shown to be fixed. Refusals after the gates (linked tests, `done_blockers`) still come one at a time.

## lens: adversary
Nothing found. Untrusted text reaching the new output is `--lens` spec (printed with `!r`, so control characters are escaped), step text and a commit error. The error text is flattened with `" ".join(split())`, and `json.dumps` escapes `\x1b`. The credential error says "(not printed)", so no secret leaks. `--dry` runs no verify command and takes no lock, and it only reads state apart from the two writes above.

## lens: edge
- LOW — cli.py:2660 — `fix` is `t.split(": ", 1)[1]`, so a step whose text contains ": " gives a wrong fix. Scenario: step "Fix: parse" produces `step 1 (Fix: parse): its last run failed; record…`, and `fix` becomes `parse): its last run failed; …`. For the red-check line, `fix` is the whole sentence. Fix: carry the fix explicitly from each gap producer, or split on the label's known prefix.
- LOW — cli.py:1640-1652 — A bad `--lens` is dropped and then `_audit_gaps` also reports "audit missing" for that lens, so one mistake gives two lines. A missing `--audit` and a missing lens both get kind `audit` (cli.py:2643), so JSON consumers can't tell them apart.
- LOW — cli.py:1640-1717 — A bare `sampo task finish ID` with no `--audit` used to fail at once. It now runs every gap check first (`_self_docs_gaps`, `_red_full_check`, git status calls, `_commit_task` dry). That makes the cheapest refusal slower, by an unmeasured amount.

## lens: operator
- LOW — cli.py:1626, 1644, 1652 — The red full check and the non-done CHANGELOG refusal were `PolicyError` (exit 2, `refused:`, a `Next:` line). They are now `UsageError` from `_gaps_text` (exit 1, no `Next:`). The hook regex `\S+ not finished\b` at hooks.py:4238 still matches the new header, and I found no caller that tests for exit 2 on finish. Say so in the CHANGELOG.
- LOW — The diff has no docs or CHANGELOG for the new `--dry` flag and the changed refusal format. The lane's Close fields may supply them, so I can't verify this.
- Cost: each refusal prints each line twice (text, then `fix:`). The `other` kind is the worst case, where `fix == text`. That adds roughly a few hundred tokens per refusal, across the ~200 refusals mined. Not a burn risk.

## lens: maintainer
- MED — plugin/tests/test_close_gates.py:221-252 — The collected lines the diff newly moves into the list (CHANGELOG, red full check, bad `--lens`, commit credential) have no test; only `--audit` is asserted. `lesson`, `why_not_caught` and `changelog` kinds are never asserted either. Deleting `early.append` for any of them fails nothing. Fix: add one test per class, plus a `--dry` on a done task.
- LOW — cli.py:2673 — `_gap_rows(b, gaps)` never uses `b`, and `_GAP_KINDS` has no rows for the file-map, self-docs, tests-only or proved gaps, so they all fall into `other`. `"docs drift"` (cli.py:2645) matches no producer text I could find.

## Acceptance criteria
- One refusal lists every missing field with its fix: met by code reading (the three `lists_all` tests match `-k lists_all`, and `run.py` supports `-k`). Not run.
- Existing finish suites stay green: not verifiable from the code. I checked `test_finish_cheap_first.py` assertions ("nothing ran", "--lens takes", "audit missing") against the new text and they still match. `test_hooks.py:2764` is unaffected.

## Implicit decisions
- Refusal format changed from `  - ` bullets to a numbered list with a count line.
- Every folded refusal now exits 1 (`UsageError`).
- A credential probe now runs even when other gaps exist.
- Kinds are chosen by substring, first match wins.
- Whitespace in gap text is normalized to one line.

## Not checked
Test execution, doc and CHANGELOG changes, and the lane-train effects.

Noticed: `_commit_task(dry=True)` runs `git add` then `git reset` on the user's real index (cli.py:3056-3061), which can unstage the user's own staged files; it deserves its own task.
