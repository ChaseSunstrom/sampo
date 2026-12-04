## lens: adversary

- HIGH — `~/.claude/foreman.lanes/T-3799/plugin/lib/fmguard.py:3330-3356` (`_subst_end`), used at 3370 — `_subst_end` misses the end of a `$( )` that holds a `case` pattern `)`. `_subst_bodies` (1827, "ends") reads these on purpose; `_subst_end` does not. It stops at the pattern's `)`, so `_masked` believes the double-quoted string is still open. A `'"'` in the case body then flips the quote state, and the real outer-shell text up to the next quote is masked as `_`. That hides `IFS=…` (and any `eval`/`source`/computed name) from `_ifs_unreadable`. The old code returned the line unmasked, so main refused it. Fix: make `_subst_end` mirror `_subst_bodies`, or return None (fail closed) when the body contains `case`, `<<`, or an unquoted `#`. Confidence: medium. I traced it by hand; I could not run it (see Not checked).

  Command line:
  ```
  echo "$(case x in x) echo '"';; esac)" ; IFS=: ; echo $y \'
  ```
  Here `IFS=:` is set in the outer shell. Then `$y` is split on `:` (for example `y=tee:~/.claude/settings.json`).

  Trace on the lane:
  1. `_subst_end` returns at `x)`.
  2. The `'` after `echo ` is masked, because the outer string is still open.
  3. The `"` in `'"'` closes that string, which is the flip.
  4. The next `'` opens a single quote. It runs to the final `\'`, because a backslash is not an escape inside a single quote.
  5. The mask is `echo "$(case x in x)…"'________'`, so `IFS` is masked.
  6. In `_ifs_unreadable`, `plain` and `hidden` are false, and `bare` has no IFS. `_IFS_NAME` does not match and `_name_computed` does not match, so it returns None. The line is not refused.

  Trace on main (`~/.claude/foreman`):
  1. `_mask_quotes` returns the text unchanged at the `$(` inside the double quotes.
  2. `_IFS_NAME` matches `IFS`.
  3. `live` contains `$`, so `split` is true.
  4. The line is refused with "IFS may be changed on a line that splits words on it".

  Verdict: the lane allows this line (at least at the IFS rule) and main refuses it.

  The same hiding applies to `eval $y` or `source f` after the `"$(case …)"` in place of the IFS part, since `_EVAL_WORD` and `_RUNS_HERE` also run on the mask. I did not trace those. A `#` comment containing a quote or `)`, or a heredoc body containing `)`, is the same class. I did not construct a balanced-quote example for either.

## Callers checked with no finding

- `_name_computed` (927): `_mask_quotes` keeps the quote characters, so `declare "$n=/"` and `export "$(echo A)=/"` still match. `printf "-v" "$(…)"` is covered by the quote-stripped second search.
- The new redirect exclusion in `_NAME_COMPUTED` (913): `read <<< x $n`, `read -r x < f $n`, `read 2>/dev/null $n` and `read -a "$n"` all still match.
- Arithmetic `"$((IFS=5))"`: the substitution is kept as code, so `IFS` stays visible.
- Backticks and non-plain `${…}` inside double quotes still fail closed (3378).
- An IFS change inside a `$( )` body cannot reach the outer shell. The recursive `_subst_bodies` check also covers any command in the body.

## Acceptance criteria

- The yeerr grep line and the scoped `IFS=: read … <<< "$a"` loop raise no refusal: not verifiable (no shell tool). The regex change at 913 is consistent with it.
- A quoted `$( )` still has its code read: met by `_masked` keeping the body, except in the desync class above.

## Implicit decisions

- The body of a double-quoted `$( )` is masked as ordinary code, with its inner quotes masked.
- An unpaired quote inside the body leaves the whole line unmasked (None).
- Inside `$( )`, `_subst_end` handles only quotes, backslashes and plain parentheses.

## Not checked

I had only Read, Grep and Glob. No shell tool was available, so I could not run `fmguard.check` on either tree. The finding above comes from a hand trace, not execution. I did not run the test suites or review the other lenses.

Noticed: none
