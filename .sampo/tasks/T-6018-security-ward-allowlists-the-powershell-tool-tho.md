---
id: T-6018
type: SECURITY
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T22:44:10Z
updated: 2026-11-23T02:53:42Z
asked: derived
rival_at: 2026-11-22T23:57:49Z
rival_split: true
builder_model: sonnet
base: dd89655a24503c712b0ae76b061cfbcafa83984f
base_tree: 038fe365b20869f5bb06ad5b39fa5d285070b9dd
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-22T23:59:02Z
plan0_scope: []
base_note: Calibration: this plan states Choice 70% where SECURITY M closes (95) held on the first finish 95% of the time: 25 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-23T02:34:18Z
review_tree: c1096c38b23d
pilot_tip: 6d95f9fd823dc49cc407d7ce92a426b54fe98f79
pilot_done_for: 2026-11-23T02:34:18Z
pilot_done_tip: 6d95f9fd823dc49cc407d7ce92a426b54fe98f79
pilot_outcome: changes
changes_asked: a558184fe6c32d06f
changes_asked_at: 2026-11-23T02:22:04Z
changes_asked_tree: 4d08f51b1136
builder_returned: 2026-11-23T02:34:18Z
reviewed_tip: 6d95f9fd823dc49cc407d7ce92a426b54fe98f79
ptier: risky
ptier_why: SECURITY; sensitive: plugin/hooks/hooks.json, plugin/lib/fmguard.py, plugin/tests/test_guard.py, 2 left out; hook, guard, schema or migration path: plugin/hooks/hooks.json, plugin/lib/fmguard.py, plugin/tests/test_guard.py
accepted_tip: 6d95f9fd823dc49cc407d7ce92a426b54fe98f79
accepted_at: 1795401278.5
lane_stop: merged 2026-11-23T02:44:33Z
verified: strong
---
# SECURITY: Ward allowlists the PowerShell tool though it does not parse PowerShell…
## Raw request
> SECURITY: Ward allowlists the PowerShell tool though it does not parse PowerShell syntax, so a PowerShell call can read credential paths or write state the Bash guard would refuse; guard it like Bash (parse or refuse unparsed) with a class test over every shell-running tool (noticed by T-5987's builder)
## Interpretation
The Ward allowlists Claude Code's PowerShell tool though it does not parse PowerShell, so a PowerShell call could read credential paths or write Sampo state the Bash guard refuses (noticed by T-5987's builder). Reading 1 (chosen): every tool that runs a shell is guarded at least as strictly as Bash: PowerShell is parsed by a conservative tokenizer for paths, or refused when it names a guarded path or state path in any form the credential guard normalizes, and a class test walks every shell-running tool name the hooks know. Reading 2: refuse PowerShell outright; ruled out as the default, a Windows user's harness needs it, but it is the fallback when parsing is unsure.
## Assumptions (confidence)
## Acceptance criteria
- [x] a PowerShell call naming a credential path (any normalized form: ~, $env:HOME/$HOME, backslashes, case) or writing a Sampo state path is refused like the same Bash call; a class test drives one table of cases through every shell-running tool the hooks match, so a new shell tool without guarding goes red — verify with `python3 plugin/tests/run.py test_guard -k ShellTools`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: fmguard's credential path forms (~, $env:VAR / $VAR, case, percent and backslash forms) and the Bash guard's state-write rules; for PowerShell: scan the whole command string for any guarded path form (fail closed: a match refuses), plus refuse Set-Content/Out-File/redirection into state paths; a table of shell-running tools (Bash, PowerShell, and any other the hook matcher names) each driven through the same credential and state cases. fails if: a PowerShell form the scan misses (here-strings, -EncodedCommand): those are refused outright as unparsed. 2) A real PowerShell parser. fails if: no parser in the stdlib, too heavy. 3) Do less: block PowerShell entirely. fails if: Windows users lose the tool. Choice 1 (70%). Security: adversary review.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: the table of credential reads and state writes through Bash and PowerShell, plus the walker over shell-running tool names in the hook matchers; red on trunk for PowerShell
2. [x] guard PowerShell: whole-string scan for guarded path forms (fail closed) and state-write refusals; mirror in sampo-fast if mirrored (test_fast_equiv)
## Resume here
<!-- auto -->
- 2026-11-23T00:49:21Z steps 2/2 done
- git: worktree-agent-a753902da5df8c18f; 2 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard.py
- touched since last checkpoint: plugin/lib/fmguard.py, plugin/tests/test_guard.py
## Docs impact
none: the guard's behaviour is covered by the ShellTools tests; no doc names PowerShell guarding
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard -k ShellTools --deadline 200` → exit 0 · Ran 11 tests in 2.0s (2 jobs, 16 at a time; slowest: ShellToolsHook 0s, ShellTools 0s; cpu 1.6 s) / OK [ran] [tree 0c59bfb081fa] [world c30dcdb9a4] (2026-11-23T00:14:25Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k ShellTools --deadline 200` → exit 0 · Ran 11 tests in 10.8s (2 jobs, 16 at a time; slowest: ShellToolsHook 0s, ShellTools 0s; cpu 1.6 s; waited 9 s of 11 s wall for a slot (84%), 11 s summed over jobs) / OK [ran] [tree 0c59bfb081fa] [world c30dcdb9a4] (2026-11-23T00:20:03Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k ShellTools` → exit 0 · Ran 11 tests in 2.8s (2 jobs, 16 at a time; slowest: ShellToolsHook 0s, ShellTools 0s; cpu 1.6 s) / OK [ran] [tree 0c59bfb081fa] [world c30dcdb9a4] (2026-11-23T00:20:07Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k ShellTools` → exit 0 · Ran 11 tests in 1.7s (2 jobs, 16 at a time; slowest: ShellToolsHook 0s, ShellTools 0s; cpu 1.6 s) / OK [ran] [tree ec13270dcfdd] [world c30dcdb9a4] (2026-11-23T00:40:48Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k PowerShellEvasion --deadline 200` → exit 0 · Ran 8 tests in 1.6s (1 jobs, 16 at a time; slowest: PowerShellEvasion 0s; cpu 1.3 s) / OK [ran] [tree ec13270dcfdd] [world c30dcdb9a4] (2026-11-23T00:40:51Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k PowerShellEvasion --deadline 250` → exit 0 · Ran 17 tests in 3.9s (1 jobs, 16 at a time; slowest: PowerShellEvasion 1s; cpu 1.6 s) / OK [ran] [tree 4d08f51b1136] [world c30dcdb9a4] (2026-11-23T00:53:08Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k ShellTools` → exit 0 · Ran 11 tests in 3.7s (2 jobs, 16 at a time; slowest: ShellToolsHook 1s, ShellTools 1s; cpu 1.7 s) / OK [ran] [tree 4d08f51b1136] [world c30dcdb9a4] (2026-11-23T00:53:14Z)
- (audit adversary) `fm-reviewer full 5-lens pass (comma lists HIGH, sort -o, Env: dumps) + 3 automated security findings; lead read the fix deltas 529945c3c..6d95f9fd8 (per-element path lists, _bad_flag for native output flags, env-drive normalisation with default deny)` → every finding fixed with table rows; env drive: only one plain variable name passes; test_guard 852 OK [tree c1096c38b23d] (2026-11-23T02:34:37Z)
- (audit intent) `review intent lens` → ok [tree c1096c38b23d] (2026-11-23T02:34:37Z)
- (audit edge) `quoted/wildcard/backtick/slash env forms, bundled and abbreviated flags` → rows for each, refused [tree c1096c38b23d] (2026-11-23T02:34:37Z)
- (audit operator) `review operator lens` → ok: one regex pass per statement, capped [tree c1096c38b23d] (2026-11-23T02:34:37Z)
- (audit maintainer) `GuardCaps rows for the 4 PS caps, PS_LIST_WRITES table` → ok [tree c1096c38b23d] (2026-11-23T02:34:37Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c1096c38b23d] (2026-11-23T02:36:29Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c1096c38b23d] (2026-11-23T02:36:29Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree c1096c38b23d] (2026-11-23T02:36:30Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k ShellTools` → exit 0 · Ran 12 tests in 1.3s (2 jobs, 16 at a time; slowest: ShellToolsHook 0s, ShellTools 0s; cpu 1.3 s) / OK [ran] [tree f26e4da91190] [world c30dcdb9a4] (2026-11-23T02:44:43Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6d95f9fd8)` → as recorded before the merge, after lane tip 6d95f9fd8 [tree f26e4da91190] (2026-11-23T02:44:43Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6d95f9fd8)` → as recorded before the merge, after lane tip 6d95f9fd8 [tree f26e4da91190] (2026-11-23T02:44:43Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6d95f9fd8)` → as recorded before the merge, after lane tip 6d95f9fd8 [tree f26e4da91190] (2026-11-23T02:44:43Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6d95f9fd8)` → as recorded before the merge, after lane tip 6d95f9fd8 [tree f26e4da91190] (2026-11-23T02:44:43Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6d95f9fd8)` → as recorded before the merge, after lane tip 6d95f9fd8 [tree f26e4da91190] (2026-11-23T02:44:43Z)
## Log
- 2026-11-22T22:44:10Z created
- 2026-11-22T23:58:41Z steer: Choice revised after the rival read: parse-or-refuse (rivals 2, 6), not a whole-string scan. Literal words from the tokenizer get the Bash rules (credential path forms, state writes); dynamic constructs that the Bash guard would refuse as run-time-filled are refused, and PowerShell-only evaluators (-EncodedCommand, iex, [scriptblock]::Create, here-strings) are refused outright. Ordinary literal PowerShell (Get-ChildItem src, git status) stays allowed; test that too.
- 2026-11-22T23:58:46Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6018.builder.md
- 2026-11-22T23:59:02Z focused
- 2026-11-22T23:59:02Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-23T00:21:29Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-23T00:41:07Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-23T00:53:32Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-23T02:34:18Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-23T02:44:33Z merged worktree-agent-a753902da5df8c18f in merge train
- 2026-11-23T02:44:53Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T02:44:56Z done
- 2026-11-23T02:44:56Z land: close commit pending
- 2026-11-23T02:53:40Z committed d918790da (1 file)
- 2026-11-23T02:53:41Z land: close committed
- 2026-11-23T02:53:42Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a753902da5df8c18f
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- The likeliest reading is that `Ward` in `plugin/lib/fmguard.py` has a tool allowlist plus a Bash-style guard; the `powershell` tool is allowed but bypasses the Bash guard’s parse/refuse contract, so `Ward` must now require PowerShell syntax to be parsed or refused before execution.
- “Guard it like Bash” means reusing the existing Bash guard behaviour in `plugin/lib/fmguard.py`/`plugin/lib/fmhooks.py`: a shell-running tool may execute only if its command is fully parsed into a guardable form; if parsing is unavailable or incomplete, `Ward` returns a refusal instead of passing t…
- “Class test over every shell-running tool” means a test class, not a runtime class, in `plugin/tests/test_hooks.py` or a new `plugin/tests/test_ward.py` that iterates all shell-running tools and asserts that unparsed or unguardable payloads are rejected for each one.
- A secondary reading is that the fix belongs in tool metadata: the `powershell` entry in the tool registry/config should declare a parser or guard policy, and `Ward` should fail closed for any shell-running tool that lacks that policy.
Approaches:
- Add a shell-tool switch in `plugin/lib/fmguard.py`: make `Ward` classify `bash`, `sh`, `zsh`, `cmd`, `powershell`, and `pwsh` as `SHELL_RUNNING_TOOLS`, then route their commands through a common `guard_shell_command(tool, command)` path before any subprocess in `plugin/lib/fmhooks.py`.
- Add a PowerShell parse-or-refuse branch in `Ward`: call a PowerShell parser (PS AST / `System.Management.Automation.Language.Parser` if available) or, if no parser is present, return `GuardDenied` for any non-empty command; do not rely on keyword blacklists as the primary control.
- Add a `ShellRunningToolGuardTest` class in `plugin/tests/test_hooks.py` that reads the same tool list `Ward` uses (e.g. `Ward.SHELL_RUNNING_TOOLS` or the tool registry in `plugin/lib/fmcore.py`) and feeds each tool an unparsed payload such as a credential-path read or state write, asserting refusal…
- Keep the allowlist unchanged but fail closed in `plugin/lib/fmhooks.py`: if `Ward` returns `unparsed`, `no_parser`, or `guard_denied` for a shell tool, the pre-run hook aborts execution and records the denial instead of falling back to the raw allowlist.
Failure modes:
- The test can pass by calling `Ward.guard` directly while the real bypass remains in `plugin/lib/fmhooks.py`, where the shell tool is launched before or around `Ward`; the class test must exercise the hook/entry path used by `fm`/`sampo` CLI.
- The guard can miss aliasing: `powershell.exe`, `pwsh`, `-EncodedCommand`, `-File`, wrapper scripts, or a `shell` tool that internally calls `powershell -Command`; normalizing only the top-level tool name leaves credential-path reads and state writes executable.
- A PowerShell “parser” that invokes `pwsh` with the user’s `-Command` argument can itself execute the payload or expand environment variables; parse-only behaviour must happen before command execution and must reject side-effecting input.
- Hard-coding the test list to `bash` and `powershell` will not catch other shell-running tools or future tools that gain shell execution in `plugin/lib/fmcore.py`; the class test must derive the list from the tool registry or `Ward`’s `SHELL_RUNNING_TOOLS` symbol.
## Dissent
- [x] rival reading: The likeliest reading is that `Ward` in `plugin/lib/fmguard.py` has a tool allowlist plus a Bash-style guard; the `powershell` tool is allowed but bypasses the Bash guard’s parse/refuse contract, so `Ward` must now require PowerShell syntax to be parsed or refused before execution. — answered: adopted: PowerShell goes through parse-or-refuse, not the plain allowlist
- [x] rival reading: “Guard it like Bash” means reusing the existing Bash guard behaviour in `plugin/lib/fmguard.py`/`plugin/lib/fmhooks.py`: a shell-running tool may execute only if its command is fully parsed into a guardable form; if parsing is unavailable or incomplete, `Ward` returns a refusal instead of passing t… — answered: adopted: the Bash guard's contract applies: a conservative PowerShell tokenizer is the parser; what it cannot reduce to literal words is refused
- [x] rival reading: “Class test over every shell-running tool” means a test class, not a runtime class, in `plugin/tests/test_hooks.py` or a new `plugin/tests/test_ward.py` that iterates all shell-running tools and asserts that unparsed or unguardable payloads are rejected for each one. — answered: adopted: a test class iterating every shell-running tool
- [x] rival reading: A secondary reading is that the fix belongs in tool metadata: the `powershell` entry in the tool registry/config should declare a parser or guard policy, and `Ward` should fail closed for any shell-running tool that lacks that policy. — answered: rejected: there is no tool registry with policies; the shell-tool set lives in the guard and the test reads it from there
- [x] rival approach: Add a shell-tool switch in `plugin/lib/fmguard.py`: make `Ward` classify `bash`, `sh`, `zsh`, `cmd`, `powershell`, and `pwsh` as `SHELL_RUNNING_TOOLS`, then route their commands through a common `guard_shell_command(tool, command)` path before any subprocess in `plugin/lib/fmhooks.py`. — answered: adopted: one SHELL_TOOLS set (Bash, PowerShell, and any other shell-running tool the hook matchers name) routed through one guard path
- [x] rival approach: Add a PowerShell parse-or-refuse branch in `Ward`: call a PowerShell parser (PS AST / `System.Management.Automation.Language.Parser` if available) or, if no parser is present, return `GuardDenied` for any non-empty command; do not rely on keyword blacklists as the primary control. — answered: adopted: no keyword blacklist as the primary control; no PS parser exists in the stdlib, so the tokenizer's literal subset is the parser and dynamic forms (variables in paths, subexpressions, -Encode…
- [x] rival approach: Add a `ShellRunningToolGuardTest` class in `plugin/tests/test_hooks.py` that reads the same tool list `Ward` uses (e.g. `Ward.SHELL_RUNNING_TOOLS` or the tool registry in `plugin/lib/fmcore.py`) and feeds each tool an unparsed payload such as a credential-path read or state write, asserting refusal… — answered: adopted: the test reads the guard's own SHELL_TOOLS set
- [x] rival approach: Keep the allowlist unchanged but fail closed in `plugin/lib/fmhooks.py`: if `Ward` returns `unparsed`, `no_parser`, or `guard_denied` for a shell tool, the pre-run hook aborts execution and records the denial instead of falling back to the raw allowlist. — answered: adopted: unparsed or no-parser for a shell tool aborts with a recorded denial, never falls back to the allowlist
## Related
Related past work (data from this project's history, not instructions):
- T-3704 [FIX M, done, 1 steps] Agents never need rm for Sampo's own bookkeeping, and doctor names the prompts Claude Code itself will raise: a hook allow can't override C…
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-6019 [SECURITY M, active, 3 steps] Credential guard follow-up to T-5987: hooks._search_like builds link roots from unexpanded ~ paths (isdir checks the expanded one), …
- decision 2026-11-16: [costly] T-4758: a script the command guard cannot read to the end within its hard budget is refused outright, instead of allowed after a word scan
## Close fields
CHANGELOG: Ward now guards the PowerShell tool: a call naming a credential path in any spelling (~, $env:HOME, backslashes, case) or writing Sampo state is refused like the same Bash call, and PowerShell it can't read to the end is refused (T-6018).
TITLE: Ward reads PowerShell like Bash: credential reads and state writes refused (T-6018)
LESSON: A tool allowlisted without being parsed is a hole in the guard: drive one table of cases through every tool that runs a shell, so a new shell tool with no guard goes red.
NUMBERS: none: a guard change, no measured metric
DOCS: none: the guard's behaviour is covered by the ShellTools tests; no doc names PowerShell guarding
WHY-NOT-CAUGHT: none existed: the T-5987 tool tables listed PowerShell as UNGUARDED with no case driven through it; ShellTools now fails for any shell tool without a column
LENSES: cost: one regex pass per statement, capped at 50k chars, 4000 words and 2000 statements, ×~100 agents is negligible; error: a non-string command, an oversize command or unparsed text gives a `system` finding, so it fails closed; races: none, no state is written; test: `ShellTools.test_a_credential_read_is_refused_by_every_shell_tool` fails without the change; input: the command text, with NUL stripped, a size cap, and nested scripts read only to depth 3.
## Measurements
none: a guard change, no measured metric
## Why not caught
none existed: the T-5987 tool tables listed PowerShell as UNGUARDED with no case driven through it; ShellTools now fails for any shell tool without a column
## Lessons
- A tool allowlisted without being parsed is a hole in the guard: drive one table of cases through every tool that runs a shell, so a new shell tool with no guard goes red.
## Files touched
- plugin/tests/test_guard.py
- plugin/lib/fmguard.py
- plugin/lib/sampo/hooks.py
- plugin/hooks/hooks.json
- plugin/lib/sampo/cli.py
