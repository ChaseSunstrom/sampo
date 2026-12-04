---
id: T-6056
type: SECURITY
tier: M
status: done
priority: urgent
scope: []
depends_on: [T-6018]
source: discovered
created: 2026-11-23T00:41:57Z
updated: 2026-11-29T23:08:23Z
asked: derived
rival_at: 2026-11-23T00:44:59Z
rival_split: true
done_in: T-6670
---
# SECURITY: the Bash guard misses wsl bash -c '<cmd>' (the nested command is not handed to…
## Raw request
> SECURITY: the Bash guard misses wsl bash -c '<cmd>' (the nested command is not handed to the Bash check), globs that reach a guarded folder (cat ~/.s*/id_rsa), and its state-path matching is case-sensitive (a case-variant path passes on a case-insensitive filesystem); sweep the class with the T-6018 PowerShell table approach: one table driven through every shell tool (found by T-6018's builder)
## Interpretation
T-6018's builder found the Bash guard itself misses three forms: wsl bash -c '<cmd>' (the nested command never reaches the Bash check), globs that expand to a guarded folder (cat ~/.s*/id_rsa), and case-variant state paths (case-sensitive matching on a case-insensitive filesystem). Reading 1 (chosen): sweep the class: hand any shell or interpreter invoked by basename (wsl, bash, sh, zsh, env, sudo -u, nice, timeout, xargs …) to the Bash check as its literal -c string or refuse; a glob in a path argument is expanded against guarded names (fnmatch over the guarded path forms) and refused on any possible match; state-path matching is case-insensitive. Reading 2: refuse every glob; ruled out, ordinary globs (*.py) are everyday work.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the Bash guard refuses a credential read reached through wsl/env/sudo/nice/timeout/xargs wrappers or a nested shell -c, a glob that can match a guarded credential name (~/.s*/id_rsa), and a case-variant Sampo state write; ordinary globs and wrappers on unguarded paths still pass; every row runs through every shell tool — verify with `python3 plugin/tests/run.py test_guard -k BashEvasion`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: fmguard's Bash statement walk, the credential path forms, T-6018's shell-by-basename table and ShellTools table; add rows for wsl/env/sudo/nice/timeout/xargs wrappers, glob-to-guarded-name matching, and case-variant state writes, driven through every shell tool. fails if: a wrapper list misses one: refuse an unknown wrapper that takes a command argument (fail closed) rather than allow. 2) Run commands in a sandbox. fails if: not available in every harness. 3) Do less: wsl only. fails if: env/sudo/xargs carry the same hole. Choice 1 (75%). Security: adversary review.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: BashEvasion table (wrappers, nested -c, guarded-name globs, case-variant state writes, plus pass rows), red on trunk  <- CURRENT
2. [ ] fmguard: wrapper hand-off or refusal, glob-vs-guarded-name match, case-insensitive state matching; mirror in sampo-fast if it decides these (test_fast_equiv)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-23T00:41:57Z created
- 2026-11-23T00:51:34Z set depends_on=['T-6018']
- 2026-11-26T01:50:16Z batched into T-6670
- 2026-11-29T23:08:23Z done in T-6670 (batch)
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: harden `plugin/lib/fmguard.py` (the Bash guard) against three specific bypasses: (a) `wsl bash -c '<cmd>'` / `wsl.exe -e` nested commands never recursed into the Bash check, (b) glob expansion reaching guarded dirs (`cat ~/.s*/id_rsa`, `?`, `[...]`, brace forms), (c) case-sensitive state…
- Narrower: fix only the three named bypasses in `fmguard.py` with per-case tests, and treat the "sweep the class / table" as a follow-up task, since T-6018's table is cited only as an approach.
- Broader: the table is the deliverable. Build a shared cross-shell bypass table (wrappers like `wsl`, `cmd /c`, `sh -c`, `env`, `xargs`; globs; case/normalization variants such as `..`, `~`, `$HOME`, backslashes) and fix whatever it exposes anywhere hooks dispatch (`plugin/lib/fmhooks.py`), not just…
- Alternative: the guard's matcher should be replaced by resolving the real path (realpath + glob expansion + casefold) before matching, rather than patching string patterns per bypass.
Approaches:
- Extend the guard's command parser in `fmguard.py`: detect wrapper launchers (`wsl [-e|--exec|bash -c]`, `wsl.exe`), extract the nested string, and recurse through the same entry the Bash check uses. Add a depth limit. Reuse whatever the PowerShell path does for `-Command` nesting, so the wrapper lo…
- Expand globs before matching: for each path-like token, run `glob`/`fnmatch` against the guarded roots (the state dir, `~/.ssh`, etc.), or invert it by matching the glob pattern against each guarded path. Resolve `~` and `$HOME` first. Fold case (`os.path.normcase` or `casefold()`) on both sides fo…
- Build the table as data (`cmd string`, `shell tool`, `expected allow|deny`) in `plugin/tests/test_hooks.py` or a fixture beside it, parametrized over every shell tool the hooks cover, mirroring T-6018's builder. Include allow rows (a benign `wsl echo`, `ls ~/.config`) so over-blocking is caught. Ga…
- Resolve-then-match (the alternative reading): tokenise with `shlex`, expand `~`, vars and globs against the real filesystem, then `realpath` + casefold and test prefix containment under guarded roots. This closes the class structurally, but costs latency and changes behaviour for non-existent paths.
Failure modes:
- Recursion covers `wsl bash -c` but not sibling forms (`wsl -e sh -c`, `wsl.exe --distribution X -- bash -lc`, quoted or escaped inner strings, `bash -c "$(…)"`), so the table passes while real variants slip through. Table rows must come from the parser's grammar rather than from the three examples.
- Glob handling depends on the live filesystem: `~/.s*` expands in the test sandbox differently from the user's machine, and under WSL `~` is a different home than the Windows one. Tests pass vacuously if the guarded folder doesn't exist in CI. Match on the pattern against guarded names, or create th…
- Case folding applied globally over-blocks on case-sensitive Linux (`State` vs `state` legitimately distinct), or folds only the final component, leaving a case-variant directory segment unmatched. The Unicode `casefold()` vs `lower()` difference can also cause mismatches.
- Added parsing and glob expansion regress hook latency (`bench_hooks.py --runs 20` budget) or raise on malformed quoting. If the guard fails open on a parser exception, that becomes a new bypass. It must fail closed.
## Dissent
- [x] rival reading: The security class is in the Bash guard's input normalization: `plugin/lib/fmguard.py` receives a top-level shell command, but for `wsl bash -c '<cmd>'` it does not unwrap the nested command before applying the Bash check. — answered: adopted: unwrap nested commands before the Bash check
- [x] rival reading: The same guard's state-path comparison is literal/case-sensitive: `plugin/lib/fmcore.py` or `plugin/lib/fmhooks.py` provides guarded state paths, and `plugin/lib/fmguard.py` matches them without expanding `~`, shell globs, or casefolding for case-insensitive filesystems. — answered: adopted: casefold and ~/$HOME expansion on state-path matching
- [x] rival reading: “T-6018 PowerShell table approach” is a table-driven sweep, not a new parser: locate T-6018’s builder in `.sampo/tasks/` or `.sampo/research/`, use its discovered shell-tool list to emit rows for every shell tool, and execute those rows through the existing hook path. — answered: adopted: reuse T-6018's table, after it lands
- [x] rival reading: The required fix is to make the Bash guard deny when any unwrapped command, expanded glob target, or casefolded state path touches a guarded path, rather than only matching the outer shell command. — answered: adopted: deny when any unwrapped command, glob pattern or casefolded state path can reach a guarded path
- [x] rival approach: Find T-6018 with `rg -n "T-6018|t6018|PowerShell" .sampo/tasks .sampo/research plugin`; identify its shell-tool builder/table emitter and reuse the row shape (tool name, argv, expected deny/allow, guarded path) as the Python sweep table in `plugin/tests/test_hooks.py` or `plugin/tests/test_fmguard_… — answered: adopted: reuse T-6018's row shape; T-6056 waits for T-6018 to land (depends_on) so it builds on that table
- [x] rival approach: Add an unwrap step to the Bash guard in `plugin/lib/fmguard.py`: recursively/iteratively extract payloads from `wsl ... bash -c`, `bash -c`, `sh -c`, `zsh -c`, `env ... -c`, `nohup ... -c`, and pass each extracted payload through the same Bash check before returning allow. — answered: adopted: bash/sh/zsh/env/nohup/nice/timeout/sudo/xargs/wsl unwrap
- [x] rival approach: Add a path-normalization step to the same guard: expand `~` and `$HOME`, normalize `.`/`..`/duplicates, expand guarded globs with `fnmatch`/`glob.glob` over known state directories from `plugin/lib/fmcore.py`/`plugin/lib/fmhooks.py`, and compare `casefold`ed paths before deciding. — answered: adopted in part: ~/$HOME expansion, . and .. normalisation and casefold; no glob.glob over the filesystem (see 15)
- [x] rival reading: Likeliest: harden `plugin/lib/fmguard.py` (the Bash guard) against three specific bypasses: (a) `wsl bash -c '<cmd>'` / `wsl.exe -e` nested commands never recursed into the Bash check, (b) glob expansion reaching guarded dirs (`cat ~/.s*/id_rsa`, `?`, `[...]`, brace forms), (c) case-sensitive state… — answered: adopted: the chosen reading
- [x] rival reading: Narrower: fix only the three named bypasses in `fmguard.py` with per-case tests, and treat the "sweep the class / table" as a follow-up task, since T-6018's table is cited only as an approach. — answered: rejected: the class sweep is the point; per-case fixes leave the next wrapper open
- [x] rival reading: Broader: the table is the deliverable. Build a shared cross-shell bypass table (wrappers like `wsl`, `cmd /c`, `sh -c`, `env`, `xargs`; globs; case/normalization variants such as `..`, `~`, `$HOME`, backslashes) and fix whatever it exposes anywhere hooks dispatch (`plugin/lib/fmhooks.py`), not just… — answered: adopted in part: table rows include cmd /c, backslash and .. forms and $HOME; fixes go where the Bash check runs, not every hook
- [x] rival reading: Alternative: the guard's matcher should be replaced by resolving the real path (realpath + glob expansion + casefold) before matching, rather than patching string patterns per bypass. — answered: rejected: realpath resolution needs the filesystem (see 15); pattern-vs-guarded-name matching closes the class without it
- [x] rival approach: Extend the guard's command parser in `fmguard.py`: detect wrapper launchers (`wsl [-e|--exec|bash -c]`, `wsl.exe`), extract the nested string, and recurse through the same entry the Bash check uses. Add a depth limit. Reuse whatever the PowerShell path does for `-Command` nesting, so the wrapper lo… — answered: adopted: wrapper unwrap recurses through the same Bash check, depth-limited; past the limit or an unknown command-taking wrapper refuses (fail closed)
- [x] rival approach: Expand globs before matching: for each path-like token, run `glob`/`fnmatch` against the guarded roots (the state dir, `~/.ssh`, etc.), or invert it by matching the glob pattern against each guarded path. Resolve `~` and `$HOME` first. Fold case (`os.path.normcase` or `casefold()`) on both sides fo… — answered: adopted: inverted form: expand ~ and $HOME, then fnmatch the token's glob pattern against each guarded path, casefolded on both sides
- [x] rival approach: Build the table as data (`cmd string`, `shell tool`, `expected allow|deny`) in `plugin/tests/test_hooks.py` or a fixture beside it, parametrized over every shell tool the hooks cover, mirroring T-6018's builder. Include allow rows (a benign `wsl echo`, `ls ~/.config`) so over-blocking is caught. Ga… — answered: adopted: table as data (cmd, shell tool, expected) over every shell tool, with allow rows to catch over-blocking
- [x] rival approach: Resolve-then-match (the alternative reading): tokenise with `shlex`, expand `~`, vars and globs against the real filesystem, then `realpath` + casefold and test prefix containment under guarded roots. This closes the class structurally, but costs latency and changes behaviour for non-existent paths. — answered: rejected: filesystem glob expansion and realpath add latency per call, miss paths that don't exist yet, and are TOCTOU-racy; the guard matches the glob pattern against the guarded path forms instead …
