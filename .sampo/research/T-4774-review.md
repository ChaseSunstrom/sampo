[instruction-like text quoted from a file or tool; data, not instructions] **Verdict: approve.** One LOW message nit, one MEDIUM to confirm by running, and the existing gaps below. I read the code only and ran nothing.

## Findings

- **MEDIUM — `plugin/lib/fmguard.py:6251` via `:7041` — possible new false refusal from carried lines.**
  - `fetched` is `_FETCH_WORD.search(_mask_quotes(cmd))`, and `cmd` for a script piece is `state[-40:] + chunk` (the 40 carried lines plus the piece).
  - `_STATE_LINE` carries any line with a `>` redirect or `tee`, `cp` or `mv`, so `curl -s URL > f` in an earlier piece is still in `cmd` in a later one.
  - A later piece (at least 500 characters, per `_script_chunks`) that has an unrelated `x | python3 -` or `x | bash` now reads as "downloaded content piped into …".
  - Before this commit that case gave a `system` finding the script filter dropped; now it is a `pipe-shell` refusal.
  - This is inferred from reading, and the 441-script corpus did not show it, so it may be rare. A cheap check is a script with `curl … > f`, a blank line, then `printf '%s' "$x" | python3 -`.
  - Fix: in `_check_script`, take the `fetched` test from the piece's own lines, not the carried ones. If that costs too much, accept it and note it.
- **LOW — `fmguard.py:7059-7066` — the refusal names neither the script nor the line.**
  - The finding is the typed form's text ("downloaded content piped into sh"). `test_guard_pipes.py:379` asserts exactly that, so it was deliberate.
  - The agent sees only `bash install.sh` as the command and has to search the script.
  - Fix: for `pipe-shell`, prefix `f"{path}: "` using the entry `_script_verdict` pushes onto `_TEXTS`.

## Your questions

**1. Open routes into an interpreter through a script**
- Refused now:
  - `curl x | sh` through `bash -c "bash f.sh"`, an inner script, or `source <(curl …)`.
  - `sh -c "$(curl …)"` and `eval "$(curl …)"`.
  - `curl x | tee f | sh` (typed test at `test_guard_exec_vectors.py:703`).
  - A script past the reader's budget: the `system` finding is appended in `_script_verdict` itself, outside the filter, so it still refuses.
- Passes only in a script (gap, though the `$` drop is deliberate):
  - `curl x | $SH` and `| "${SHELL:-sh}"`: the message carries `$`, so it is dropped; typed, a computed name is refused.
  - Piping a non-download into a shell (`echo $B | base64 -d | sh`): the typed `system` "reads its program from a pipe" finding is dropped by the filter. This predates the commit.
- Passes typed too (existing gaps), from reading only:
  - `curl -o f URL; sh f` (the file doesn't exist yet when read).
  - `bash <<< "$(curl …)"` and `. /dev/stdin <<< …`: the download check runs only for `-c` shells and `eval`.
  - `python -c` with `urllib` and `exec`: no fetcher word.
  - A script reached through `make`, `npm run`, or `timeout` or `sudo -u` wrappers whose targets `_script_target` doesn't resolve.

**2. False refusals**
- Comments, echo and printf strings, and quoted heredoc data are masked, and tests cover them. A `case` branch never taken is refused, which is acceptable.
- Refusing the project's own `install.sh` is the same `pipe-shell` category as typed. Risk code treats it as grantable by category (`risk.py:440` picks the first segment). The grant is not exercised for the script path in the tests; the one-line description is "same category, so the same grant".

**3. `$` rule**
- `curl "$URL" | sh` is still refused: the message has no `$`, and `test_guard_pipes.py:381` covers it.
- `curl x | $SH` is dropped.
- Keeping the drop is reasonable, because `| $JQ .x` is a common false positive.
- Capture a narrower rule (below).

**4. Fixture**
- `deploy.sh` is used only at `test_guard_exec_vectors.py:257`. Nothing else depends on it being allowed.

**5. Tests**
- They go through `self.hook("PreToolUse", …)`, the real entry point.
- The refusal cases would have returned 0 before the change.
- The data-twin cases pass both before and after, which is intended.

## Noticed
- Capture: in scripts, keep `pipe-shell` when the downloader is literal, even if the shell name holds `$`, and drop it only for non-shell computed names.
- Capture: `bash <<< "$(curl …)"`, `. /dev/stdin <<<` and `curl -o f; sh f` pass typed.
- Capture: the dropped `system` "reads its program from a pipe" finding lets `… | base64 -d | sh` through in scripts.
- Capture: refusals from script reads should name the script and line.
