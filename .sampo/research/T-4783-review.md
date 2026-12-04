**Verdict: changes needed.** One fail-open the brief names; the rest is low.

**MEDIUM: a failed `rev-list` or name-only `diff` reads as "nothing to scan", so the lane passes.**
- Where: `lanes.py:3014` (`_git(main, "rev-list", …).stdout.split()`), `lanes.py:3047` and `train.py:545` (the `diff --name-only` that builds `files`).
- Both use `lanes._git` / `c._git` with `proc=True`. That runner never raises: a timeout (120 s) gives rc 124, empty stdout. On a loaded host that is plausible.
- If the `rev-list` fails, `picks == []`. The commit and message scan is skipped, and the tree scan still runs and finds nothing in the final tree. A term added in commit 1 and removed in commit 2 then reaches the trunk, which is exactly the "scan timing out must hold the lane" case.
- If the `diff` fails, `files == []`, so `paths = set()`. `_private_hits` filters its blobs by `f in paths`, so no file is scanned at all, and the guard loop is skipped too.
- Fix: in `private_refusal`, check `.returncode` on both calls and return the "can't be shown clean" string. Better, compute `files` inside it so both callers share one path.

**LOW: a scan failure gets the wrong advice and leaves no trace.**
- `lanes.py:3018` returns the fixed "scan failed" text. `merge` (`lanes.py:3053`) and `_held` (`train.py:548`) append "redact it … amend the commits that carry it", which is wrong when git failed, not a term.
- Nothing is logged, so the cause can't be diagnosed. Hiding the git text is right, because `release._git` quotes up to 300 chars of stdout on failure, which can hold diff text.
- Fix: log an event with the exception class only, and use different trailing advice ("run it again").

**LOW: an `OSError` escapes and aborts the whole train.**
- `release.py:396` runs `tempfile.mkdtemp` outside the `try`, and `private_refusal` catches only `cli.UsageError`.
- In `_run`'s row loop (`train.py:753`) an `OSError` from `_held` aborts the train for every lane, instead of holding one.
- Fix: `except (cli.UsageError, OSError)` in `private_refusal`.

**LOW: an empty or unreadable term list passes, with no signal.**
- `core.py:2837` returns `[]` on `OSError` or `ValueError`, and `_private_hits` then returns `[], []`. Ship behaves the same, so ship isn't a backstop for this case.
- `test_lane_train.py:678` asserts this pass for the removed-list case only; the unreadable and corrupt-file cases are not tested.
- Fix: none needed in this commit; a one-line note in the train output when no list is set would help.

**Checked, no defect found**
- **Leak:** the row, `private_where` and `private_lines` carry only shas, redacted file names and line numbers. The scan's own `UsageError` text is replaced by a fixed string. Tests use the invented `zorblat-private.example` and `example-private`.
- **Exactly once:** a one-id merge checks once in `merge` (before `--unverified`, `--no-check` and criteria), and the train skips `_held` when `judged[id] == tip`. A moved tip gives `MOVED`, and `merge` already checked at its own tip. The only callers of `_run` and `train` are `_merge_gated`, `land` and `lane train`. A lane re-added to a train goes through `_held` again.
- **Tip pinning:** `tip` is a sha, and the train merges the pinned `tips`.
- **Single merge:** the wording matches the updated `test_lanes.py:197`, with `(lines …)` added. I found no stop mark or event changes in the code I read, but the pre-change code wasn't viewable, so I can't confirm nothing else shifted.
- **Merge commits:** the `diff s^ s` scan covers a merge's tree.

**Tests**
- The "once" test counts real calls of `release._private_hits`. The train and later-cleaned-commit tests would fail without the change.
- Missing:
  - no test for `--unverified`;
  - none for a tip that moved after the check;
  - none for a message-only term;
  - none for a merge commit;
  - none for a failing `rev-list` (the MEDIUM above). That case should fail the lane, and the existing scan-failure test (`:670`) mocks only `_private_hits`.

**Noticed**
- `release.py:394`: with `files == []` the scan builds an empty `spec` and greps the whole tree, then discards the result.
- `serve.py:702` and `pr.py` land through other paths (`merge --ff-only`, `gh pr merge`) with no private-term check.
- The check runs serially, about 2 git calls per commit per lane, before `_fan`. A lane with hundreds of commits on a busy host adds minutes. I did not measure it.
