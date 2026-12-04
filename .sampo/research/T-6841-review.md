T-6841 review pass 1 (sampo:fm-reviewer, read-only, no shell). Verdict was: changes needed.

adversary
- HIGH core.py _blank_strings: an f-string's closing quote opened a string over later code. f"{x}"; exec(p); print("hi") hid exec( (HEAD's regex had it too). Fixed: an f-string keeps the rest of its line.
- HIGH core.py _blank_strings: a one-character f-prefix lookbehind read `if''` as an f-prefix; y = 1 if'' else exec(p) or 'z' hid exec(. Fixed: the prefix must be a whole word (lazy _FSTRING_PREFIX).

intent
- MEDIUM T-6079: git_checked had no caller; the AC passed with the fail-open gate unchanged. Fixed: release.py _gated_pass (its .github and CI-path diff reads) now use c.git_checked and fail closed; scope widened with a logged reason.

maintainer
- MEDIUM test_core.py: no test failed without the bypasses. Fixed: test_sensitive_apostrophe_after_an_fstring_or_a_keyword_does_not_hide_exec.
- LOW git_checked dead until migration. Fixed by the release.py caller.

edge
- clean. Lead, unverified: _blank_strings copies text[:i] per quote (quadratic on a long one-line diff). Fixed anyway: the prefix check reads a 3-char slice.

operator
- clean.

Not checked by the reviewer: no test run; no repro run.
