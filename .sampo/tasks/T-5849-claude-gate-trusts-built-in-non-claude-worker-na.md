---
id: T-5849
type: SECURITY
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/smith.py, plugin/tests/test_claude_gate.py, docs/map/ops-2.md, plugin/README.md]
depends_on: []
source: discovered
created: 2026-11-22T12:37:38Z
updated: 2026-11-22T19:11:47Z
asked: derived
builder_model: sonnet
base: b522e91d67e8397b16b0fc42ca5d9733626781d5
base_tree: 7c86cbe986dfcce436fc9aaa4803a4527edc3448
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-22T13:24:38Z
plan0_scope: [plugin/lib/sampo/smith.py, plugin/tests/test_claude_gate.py, docs/map/ops-2.md, plugin/README.md]
pilot_for: 2026-11-22T15:47:52Z
review_tree: 96ccb376d59b
changes_asked: a3a8a4bf4a7becc46
changes_asked_at: 2026-11-22T15:23:46Z
changes_asked_tree: 96ccb376d59b
builder_returned: 2026-11-22T15:47:52Z
reviewed_tip: e728f3a30823ace62a662f26812a7e8f5777af6a
ptier: risky
ptier_why: SECURITY; sensitive: plugin/lib/fmguard.py, plugin/lib/sampo/cardauthor.py, plugin/tests/test_cardauthor.py, 3 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py
accepted_at: 1795362549.8
lane_stop: merged 2026-11-22T19:08:26Z
verified: strong
unproven: [docs]
---
# Claude gate trusts built-in non-Claude worker names (codex, aider) by basename: a PATH…
## Raw request
> Claude gate trusts built-in non-Claude worker names (codex, aider) by basename: a PATH shim named codex that execs claude passes, and AIDER_MODEL or .aider.conf.yml can point aider at a Claude model. Pin built-ins to their resolved real binary and refuse Claude model-selection env or config for them (T-5812 review)
## Interpretation
Reading 1 (chosen): close the three holes the T-5812 review and its follow-up named in the Claude gate's worker judgement: built-ins trusted by name, interpreter declarations pinning only the interpreter, and the check-then-exec race. Reading 2 (ruled out): rebuild the gate as a sandbox that stops a non-Claude worker from calling Claude at run time; out of scope, the gate judges what is launched, not what a launched program does later.
## Assumptions (confidence)
## Acceptance criteria
- [x] A built-in non-Claude worker name (NON_CLAUDE_WORKERS: codex, gemini, aider, ...) counts as non-Claude only when argv[0] resolves to a file that is not the Claude CLI: a realpath whose basename is claude, or a script (shebang or under 1 MB text) whose words run claude (judged by _claude_words on its lines), is judged as Claude; aider with AIDER_MODEL, --model or a .aider.conf.yml / ~/.aider.conf.yml model naming claude, anthropic, sonnet, opus or haiku is judged as Claude — verify with `python3 plugin/tests/run.py test_claude_gate -k builtin`
- [x] sampo claude-bench worker NAME refuses a spec whose argv[0] is an interpreter, shell or wrapper (sh, bash, zsh, dash, fish, env, python*, node, deno, bun, perl, ruby, php, lua, osascript, nice, nohup, timeout, xargs), naming the fix (make the script executable with a shebang and declare it as argv[0]) — verify with `python3 plugin/tests/run.py test_claude_gate -k interpreter`
- [x] worker_argv runs the checked file: for a declared or built-in worker, argv[0] becomes the realpath the check resolved, and on Linux the process execs the file it hashed (opened once, hashed from the fd, run as /proc/self/fd/N with that fd passed), so a swap after the check runs nothing new — verify with `python3 plugin/tests/run.py test_claude_gate -k checked_file`
## Non-goals
## Approach (options → choice → why)
Complete version: built-ins judged by the file they resolve to (not the name), aider's model sources refused when they name Claude, declarations limited to self-contained command files, and the checked file is the executed file.
Option 1: judge built-ins by their resolved file plus aider's model sources, refuse interpreter declarations, exec the hashed fd. Likely outcome: all three holes closed in smith.py with no new state. Failure mode: a codex installed as a node script wrapper reads as a script; it is judged by its words, so it stays non-Claude unless it runs claude.
Option 2: pin built-ins at first use like declarations. Likely outcome: shims after first use are caught. Failure mode: an install update flips the built-in to Claude and blocks work, and a first use can already be a shim.
Option 3: pin every file argument of an interpreter template and hash the template. Likely outcome: python3 script.py declarations keep working. Failure mode: files loaded indirectly (imports, sourced files) are unpinned, so the pin promises more than it checks.
Option 4: refuse every undeclared worker. Likely outcome: the gate is simplest. Failure mode: codex/gemini users who never needed a declaration are blocked.
5) do less: only exec the checked realpath (no fd exec, no built-in file judging). Likely outcome: the PATH race closes. Failure mode: shims named codex and interpreter declarations still pass, which the review rated MEDIUM.
Choice 1 (80%): it closes the named holes without new state or blocking real non-Claude CLIs; a declaration of an interpreter template gets a clear fix (declare the executable script itself).
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red first in plugin/tests/test_claude_gate.py: a PATH shim named codex that is a shell script running claude is judged Claude; a codex symlink to a claude binary is Claude; aider with AIDER_MODEL=claude-sonnet / --model anthropic/... / a .aider.conf.yml model: claude... is Claude; a real non-Claude codex stand-in stays non-Claude.
2. [x] smith.py: a helper that resolves a built-in's argv[0] (which/realpath) and judges the file (basename, small-script words), plus aider's model sources; claude_worker uses it for NON_CLAUDE_WORKERS names. Fail closed on read errors.
3. [x] Red first: claude-bench worker refuses interpreter/shell/wrapper argv[0] specs with the fix named; then the refusal in the declaration verb (cmd_claude_bench / worker_pin caller).
4. [x] Red first: worker_argv swaps argv[0] to the checked realpath; on Linux open+hash the fd and exec /proc/self/fd/N (pass_fds), elsewhere the realpath; a file swapped after the check is not what runs (test swaps the file between check and spawn via a hook point).
5. [x] Docs: ops-2 / README lines for the declaration refusal; docstrings name T-5849.
## Resume here
<!-- auto -->
- 2026-11-22T15:46:12Z steps 5/5 done
- git: worktree-agent-a7efa980c4a65cde1; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_claude_gate.py, docs/map/ops-2.md, README.md
## Docs impact
docs/map/ops-2.md, README.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_claude_gate -k builtin` → exit 0 · Ran 11 tests in 2.9s (1 jobs, 16 at a time; slowest: BuiltinWorkerFile 1s; cpu 1.6 s) / OK [ran] [tree f74b6aa172ba] [world c30dcdb9a4] (2026-11-22T13:38:52Z)
- (step 3) `python3 plugin/tests/run.py test_claude_gate -k interpreter` → exit 0 · Ran 3 tests in 4.6s (1 jobs, 16 at a time; slowest: InterpreterDeclaration 2s; cpu 2.7 s) / OK [ran] [tree f74b6aa172ba] [world c30dcdb9a4] (2026-11-22T13:39:04Z)
- (step 4) `python3 plugin/tests/run.py test_claude_gate -k checked_file` → exit 0 · Ran 7 tests in 3.2s (1 jobs, 16 at a time; slowest: CheckedFile 1s; cpu 1.9 s) / OK [ran] [tree f74b6aa172ba] [world c30dcdb9a4] (2026-11-22T13:39:08Z)
- (step 2) `python3 plugin/tests/run.py test_claude_gate test_code_worker` → exit 0 · Ran 0 tests in 18.7s (0 jobs, 16 at a time; slowest: ; cpu 11.3 s); 142 more green in the cache / OK [ran] [tree f74b6aa172ba] [world c30dcdb9a4] (2026-11-22T13:39:29Z)
- (step 5) `python3 plugin/tests/run.py test_docs -k MapShards` → exit 0 · Ran 4 tests in 1.8s (1 jobs, 16 at a time; slowest: MapShards 0s; cpu 1.3 s) / OK [ran] [tree ffbe80781f6a] [world c30dcdb9a4] (2026-11-22T13:45:08Z)
- `python3 plugin/tests/run.py test_claude_gate -k builtin -k interpreter -k checked_file` → ✗ exit 1 · Ran 21 tests in 11.3s (3 jobs, 16 at a time; slowest: CheckedFile 1s, InterpreterDeclaration 1s, BuiltinWorkerFile 1s; cpu 6.9 s) / FAILED (3 classes: test_claude_gate.InterpreterDeclaration, test_claude_gate.CheckedFile, test_claude_gate.BuiltinWorkerFile) (start tree + this task's tests) [ran] [tree ffbe80781f6a] [world c30dcdb9a4] (2026-11-22T13:45:29Z)
- `python3 plugin/tests/run.py test_claude_gate -k builtin -k interpreter -k checked_file` → exit 0 · Ran 21 tests in 7.9s (3 jobs, 16 at a time; slowest: InterpreterDeclaration 2s, CheckedFile 1s, BuiltinWorkerFile 1s; cpu 4.0 s) / OK [ran] [tree ffbe80781f6a] [world c30dcdb9a4] (2026-11-22T13:45:29Z)
- (step 1) `python3 plugin/tests/run.py test_claude_gate` → exit 0 · Ran 0 tests in 7.9s (0 jobs, 16 at a time; slowest: ; cpu 6.3 s); 80 more green in the cache / OK [ran] [tree f19c29775827] [world c30dcdb9a4] (2026-11-22T14:06:22Z)
- `python3 plugin/tests/run.py test_claude_gate -k BuiltinTrust` → ✗ exit 1 · Ran 13 tests in 8.6s (1 jobs, 16 at a time; slowest: BuiltinTrust 1s; cpu 5.9 s) / FAILED (1 classes: test_claude_gate.BuiltinTrust) (start tree + this task's tests) [ran] [tree f19c29775827] [world c30dcdb9a4] (2026-11-22T14:06:36Z)
- `python3 plugin/tests/run.py test_claude_gate -k BuiltinTrust` → exit 0 · Ran 13 tests in 2.9s (1 jobs, 16 at a time; slowest: BuiltinTrust 1s; cpu 2.0 s) / OK [ran] [tree f19c29775827] [world c30dcdb9a4] (2026-11-22T14:06:36Z)
- (step 1) `python3 plugin/tests/run.py test_claude_gate test_code_worker test_code_hardening` → exit 0 · Ran 0 tests in 26.2s (0 jobs, 16 at a time; slowest: ; cpu 21.5 s); 186 more green in the cache / OK [ran] [tree f1528e89a3b8] [world c30dcdb9a4] (2026-11-22T14:38:03Z)
- `python3 plugin/tests/run.py test_claude_gate -k RoundTwo` → ✗ exit 1 · Ran 11 tests in 8.8s (1 jobs, 16 at a time; slowest: RoundTwo 1s; cpu 5.8 s) / FAILED (1 classes: test_claude_gate.RoundTwo) (start tree + this task's tests) [ran] [tree f1528e89a3b8] [world c30dcdb9a4] (2026-11-22T14:38:18Z)
- `python3 plugin/tests/run.py test_claude_gate -k RoundTwo` → exit 0 · Ran 11 tests in 2.7s (1 jobs, 16 at a time; slowest: RoundTwo 1s; cpu 1.9 s) / OK [ran] [tree f1528e89a3b8] [world c30dcdb9a4] (2026-11-22T14:38:18Z)
- `python3 plugin/tests/run.py test_claude_gate -k RoundThree` → ✗ exit 1 · Ran 11 tests in 4.6s (1 jobs, 16 at a time; slowest: RoundThree 1s; cpu 4.3 s) / FAILED (1 classes: test_claude_gate.RoundThree) (start tree + this task's tests) [ran] [tree a11d1d484a4f] [world c30dcdb9a4] (2026-11-22T15:10:05Z)
- `python3 plugin/tests/run.py test_claude_gate -k RoundThree` → exit 0 · Ran 11 tests in 1.9s (1 jobs, 16 at a time; slowest: RoundThree 1s; cpu 1.7 s) / OK [ran] [tree a11d1d484a4f] [world c30dcdb9a4] (2026-11-22T15:10:05Z)
- (step 1) `python3 plugin/tests/run.py test_claude_gate` → exit 0 · Ran 102 tests in 55.3s (20 jobs, 16 at a time; slowest: ClaudeGate.test_every_claude_start_path_is_gated 45s, ClaudeGate.test_each_backstop_gates_itself 44s, UserDeclaredWorker 3s; cpu 76.2 s) / OK [ran] [tree a11d1d484a4f] [world c30dcdb9a4] (2026-11-22T15:11:03Z)
- `python3 plugin/tests/run.py test_claude_gate -k RoundFour` → ✗ exit 1 · Ran 15 tests in 8.9s (1 jobs, 16 at a time; slowest: RoundFour 2s; cpu 6.3 s) / FAILED (1 classes: test_claude_gate.RoundFour) (start tree + this task's tests) [ran] [tree 118a61788a4e] [world c30dcdb9a4] (2026-11-22T15:45:17Z)
- `python3 plugin/tests/run.py test_claude_gate -k RoundFour` → exit 0 · Ran 15 tests in 3.9s (1 jobs, 16 at a time; slowest: RoundFour 3s; cpu 3.0 s) / OK [ran] [tree 118a61788a4e] [world c30dcdb9a4] (2026-11-22T15:45:17Z)
- (audit intent) `builder ran after merging foreman/build, uncached: test_claude_gate test_left_out test_docs 247 OK, test_code_worker test_code_hardening 95 OK, test_run -k EnvClassified 1 OK; RoundFour 15 tests red on the start tree, green after` → pass: the Claude gate holds round 4: every aider key route, codex attached short flags, unfollowable shebangs refused [tree 953bdeb8281c] (2026-11-22T15:49:08Z)
- (audit adversary) `four security rounds (two opus reviewers, two automated); round 4 items each pinned by a red case` → pass: interpreter runs from its pinned realpath unless the chain is sealed; writable interpreter, binary or package js refused; exec-time hash never cached; neutral-host OPENAI_API_BASE proxy captured as a follow-up [tree 953bdeb8281c] (2026-11-22T15:49:08Z)
- (audit edge) `read the env-file and config readers and the hash cache` → pass: unreadable or odd files read as bounded text; cache holds 8 files keyed by stat incl. ctime; forged mtime gives no stale hash [tree 953bdeb8281c] (2026-11-22T15:49:08Z)
- (audit operator) `checked cost per worker start` → pass: one stat per declared file, hash only on a changed stat key; PYTHON* dropped only for worker starts, a verify run keeps the project's [tree 953bdeb8281c] (2026-11-22T15:49:08Z)
- (audit maintainer) `read smith.py's new helpers and the round-4 map bullet` → pass: _aider_claude, _hold_file, worker_env, _stat_key named in docs/map/ops-2.md; models.py interp carry has no model-level test (follow-up) [tree 953bdeb8281c] (2026-11-22T15:49:09Z)
- (ac 1) `python3 plugin/tests/run.py test_claude_gate -k builtin` → exit 0 · Ran 11 tests in 2.9s (1 jobs, 16 at a time; slowest: BuiltinWorkerFile 1s; cpu 1.8 s) / OK [ran] [tree c86b0da36eb9] [world c30dcdb9a4] (2026-11-22T19:11:04Z)
- (ac 2) `python3 plugin/tests/run.py test_claude_gate -k interpreter` → exit 0 · Ran 12 tests in 3.5s (6 jobs, 16 at a time; slowest: InterpreterDeclaration 2s, RoundThree 0s, RoundFour 0s; cpu 3.5 s) / OK [ran] [tree c86b0da36eb9] [world c30dcdb9a4] (2026-11-22T19:11:04Z)
- (ac 3) `python3 plugin/tests/run.py test_claude_gate -k checked_file` → exit 0 · Ran 7 tests in 2.3s (1 jobs, 16 at a time; slowest: CheckedFile 1s; cpu 1.7 s) / OK [ran] [tree c86b0da36eb9] [world c30dcdb9a4] (2026-11-22T19:11:04Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e728f3a30)` → as recorded before the merge, after lane tip e728f3a30 [tree c86b0da36eb9] (2026-11-22T19:11:04Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e728f3a30)` → as recorded before the merge, after lane tip e728f3a30 [tree c86b0da36eb9] (2026-11-22T19:11:04Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e728f3a30)` → as recorded before the merge, after lane tip e728f3a30 [tree c86b0da36eb9] (2026-11-22T19:11:04Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e728f3a30)` → as recorded before the merge, after lane tip e728f3a30 [tree c86b0da36eb9] (2026-11-22T19:11:04Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e728f3a30)` → as recorded before the merge, after lane tip e728f3a30 [tree c86b0da36eb9] (2026-11-22T19:11:04Z)
## Log
- 2026-11-22T12:37:38Z created
- 2026-11-22T12:44:51Z also: T-5812's pinned declaration checks the file's hash before exec; an agent that swaps the file between check and exec races past it. Close it by opening the file, hashing the fd and executing that fd (/proc/self/fd/N), for declared and built-in workers alike
- 2026-11-22T12:45:29Z automated security review of T-5812 (two MEDIUM): (1) a declared spec whose argv[0] is an interpreter or shell (python3 script.py, sh -c, env) pins only the interpreter, so an agent can edit the script: pin every file argument in the template plus the template string itself, or refuse interpreters/shells/env as argv[0]; (2) after the check the worker is still exec'd by PATH lookup: exec the verified realpath, better the opened-and-hashed fd (/proc/self/fd/N). Both in scope here; T-5812 lands first (user-only declaration, none made yet)
- 2026-11-22T13:23:46Z planned: it has criteria and steps
- 2026-11-22T13:23:46Z set tier=M, scope=['plugin/lib/sampo/smith.py', 'plugin/tests/test_claude_gate.py', 'docs/map/ops-2.md', 'plugin/README.md']
- 2026-11-22T13:24:20Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5849.builder.md
- 2026-11-22T13:24:38Z focused
- 2026-11-22T13:24:38Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-22T13:45:47Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T14:07:00Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T14:41:38Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T15:12:51Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T15:47:52Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T19:08:26Z merged worktree-agent-a7efa980c4a65cde1 in merge train
- 2026-11-22T19:10:29Z scope: widened by the lane diff reviewed and merged at tip e728f3a30 (land)
- 2026-11-22T19:11:17Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:11:34Z done
- 2026-11-22T19:11:34Z land: close commit pending
- 2026-11-22T19:11:45Z committed 3cbe89904 (1 file)
- 2026-11-22T19:11:46Z land: close committed
- 2026-11-22T19:11:47Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a7efa980c4a65cde1
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-2807 [CLEAN M, done, 3 steps] The foreman-ui mod says Sampo on screen: pane, band, toasts, README and tools text (T-2742 step 5) — lesson: Merge overlapping renames by…
- T-2808 [CLEAN M, done, 3 steps] Agents, plugin and marketplace descriptions, install.sh's messages and the last skill, command and README lines say Sampo (T-2742 step 5)…
- decision 2026-11-22: T-5584 andon: a custom non-Claude --worker name stays refused while claude-bench is off (fail closed), and the bench child stays gated even with the…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_ambient.py, plugin/tests/test_big_adopt.py, plugin/tests/test_board_export.py, plugin/tests/test_bookke…
## Close fields
CHANGELOG: The Claude worker gate judges a built-in non-Claude worker name by the file it resolves to (a PATH shim running claude, an aider on a Claude model), refuses a declaration of an interpreter, shell or wrapper, and runs the file it hashed instead of the name (T-5849).
TITLE: Claude gate judges built-in workers by file and runs the checked file (T-5849)
LESSON: A trust check on a name is void unless the file it resolves to is the file that runs: judge, hash and exec the same opened file.
NUMBERS: none: a security fix, no metric moved
DOCS: docs/map/ops-2.md, README.md
WHY-NOT-CAUGHT: none: the T-5812 tests pinned declared names only, and no test used a built-in name backed by a shim or a swapped file.
## Measurements
none: a security fix, no metric moved
## Why not caught
none: the T-5812 tests pinned declared names only, and no test used a built-in name backed by a shim or a swapped file.
## Lessons
- A trust check on a name is void unless the file it resolves to is the file that runs: judge, hash and exec the same opened file.
## Files touched
- plugin/tests/test_claude_gate.py
- plugin/lib/sampo/smith.py
- plugin/lib/sampo/cli.py
- README.md
- docs/map/ops-2.md
- .fm-scratch/new_block.py
- .fm-scratch/splice.py
- .fm-scratch/trust_new.py
- .fm-scratch/splice2.py
- plugin/lib/sampo/models.py
