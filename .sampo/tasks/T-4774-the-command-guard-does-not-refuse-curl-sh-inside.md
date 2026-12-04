---
id: T-4774
type: SECURITY
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-16T02:07:09Z
updated: 2026-11-17T08:43:08Z
builder_model: haiku
base: b2eff1f27ee77b75665fd3fd5dabb5dbe9a09261
base_tree: 5b10e2966d059a9800537d56664a6443a1681cc0
predict_minutes: 20
predict_attempts: 1
plan0_at: 2026-11-16T08:18:29Z
plan0_scope: []
builder_returned: 2026-11-16T08:47:49Z
lane_stop: merged 2026-11-16T09:54:59Z
verified: strong
unproven: [docs]
lane_verified: 919908b2e9f71f056612979879d25a7da5da9e22
---
# The command guard does not refuse 'curl … | sh' inside a script file that is then run:…
## Raw request
> SECURITY!: the command guard does not refuse 'curl … | sh' inside a script file that is then run: fmguard._check_script keeps only some literal findings from a script file and drops pipe-shell, though its comment says a pipe into a shell is caught (found by T-1390's builder with the real hook, 2026-11-15). Typed as the command it is refused. Wanted: a download piped into a shell is refused the same whether typed or inside a script the command runs, with a test through the real hook
## Interpretation
The command guard reads a script file that a command is about to run (fmguard._check_script) and keeps only some finding kinds from it (rm-outside, self-authorize, state-direct, core under /state, system). A line that pipes a download into a shell (curl or wget into sh, bash, python and the like) is refused when typed as a command, but the same line inside a script file passes: the pipe-shell finding is dropped by the kept-kinds filter, though the function's comment says a pipe into a shell is caught. Found twice on 2026-11-15, by T-1390's builder with the real hook and by T-1390's reviewer reading the filter. Wanted: a script file's download-into-interpreter line is refused with the same message and the same grant as the typed form, in every script the guard reads (also a script run by a script, as far as the guard already follows the chain). Reading two (ruled out): keep every finding kind from scripts; the filter exists because script text gives uncertain findings (variables not known, branches not taken), and T-4758 measured the false refusals on 728 real scripts, so widening to all kinds would refuse ordinary scripts. Reading three (ruled out): only for scripts under a skill folder; the gap is the same for any script.
## Assumptions (confidence)
## Acceptance criteria
- [x] a script file that pipes a download into a shell or interpreter is refused through the real hook like the typed form, in a function body and one script down the chain; the data twins (comment, heredoc data, echo, curl into jq) stay allowed — verify with `python3 plugin/tests/run.py test_guard_pipes`
- [x] the corpus of real scripts: the count refused before and after is reported, each new refusal listed and true — verify with `python3 plugin/tests/run.py test_guard`
## Non-goals
No change to the typed-command check. No download-then-run detection across two lines (captured separately if the builder finds it cheap to state). No change to which scripts are read or the time budget (T-4758).
## Approach (options → choice → why)
Option A: use what exists: the typed command's pipe-shell check (the same function and message), _check_script's kept-kinds filter, T-4758's corpus measure of real scripts (the scripts under the user's ops folder and the repo), test_guard_pipes and the script tests T-4758 added. Failing tests first with the real hook entry: a script holding curl URL | sh, wget -qO- URL | bash, curl URL | python3 -, a download in a function body, a script run by a script; twins that must stay allowed: curl URL | jq, curl -o FILE URL then a later sh FILE is out of scope (say so), a pipe-shell line in a comment or a heredoc body that is data, an echoed string. Then add the kind to the kept set only when the finding is certain in script text (the download command and the interpreter are literal words of one pipeline, not variables). Then run the corpus measure and report how many real scripts become refused, listing each (expected none or a handful of installers; each is a true finding). Likely outcome: 20 to 50 lines in fmguard.py and a test class. fails if: the corpus shows ordinary scripts refused for lines that are data (then the certainty rule is too loose: tighten and re-measure). Option B: refuse any script that contains the words curl and sh. Likely outcome: 5 lines. fails if: it reads meaning by word list, refuses scripts that download a file and separately run sh, and misses wget or python. Option C: do less: correct the comment to say scripts are not checked for it. Likely outcome: one line. fails if: the gap stays, and skills hand the model third-party script paths (T-1390). Choice A (85%).
## Risks and rollback
Risk: a false refusal of a real script blocks a session's own tooling; the corpus measure before and after bounds it, and the refusal names the line and the grant. Risk: the guard's CPU per command grows; report the corpus run's CPU before and after. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] failing hook tests and twins; the kept kind with its certainty rule; corpus measure before and after; guard modules green; comment corrected; map note
## Resume here
<!-- auto -->
- 2026-11-16T08:44:42Z steps 1/1 done
- git: worktree-agent-a8fa48fc4398ef6d1; 0 uncommitted
- touched since last checkpoint: .fm-scratch/corpus.py, .fm-scratch/probe.py, plugin/lib/fmguard.py, plugin/tests/test_guard_pipes.py, plugin/tests/test_guard_exec_vectors.py, docs/map/files-lib-5.md
## Docs impact
docs/map/files-lib-5.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard_pipes` → exit 0 · Ran 18 tests in 7.0s (12 jobs, 8 at a time; slowest: ScriptPipeShell 2s, DataRead 0s, EvalVarsAndComputedNames 0s; cpu 6.7 s) / OK [ran] [tree f9cd135614ee] [world c30dcdb9a4] (2026-11-16T08:19:47Z)
- (step 1) `python3 plugin/tests/run.py test_guard_pipes` → exit 0 · Ran 18 tests in 7.0s (12 jobs, 8 at a time; slowest: ScriptPipeShell 2s, DataRead 0s, EvalVarsAndComputedNames 0s; cpu 6.7 s) / OK [ran] [tree f9cd135614ee] [world c30dcdb9a4] (2026-11-16T08:19:47Z)
- (step 1) `python3 plugin/tests/run.py test_guard_pipes test_guard_exec_vectors` → exit 0 · Ran 1 tests in 3.7s (1 jobs, 8 at a time; slowest: ScriptHook 0s; cpu 3.2 s); 93 more green in the cache / OK [ran] [tree 01fb214a8e81] [world c30dcdb9a4] (2026-11-16T08:25:57Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_pipes` → exit 0 · Ran 20 tests in 7.6s (12 jobs, 8 at a time; slowest: ScriptPipeShell 2s, DataRead 0s, EvalVarsAndComputedNames 0s; cpu 7.7 s) / OK [ran] [tree 9a83c4768bf9] [world c30dcdb9a4] (2026-11-16T08:40:52Z)
- `python3 plugin/tests/run.py test_guard_exec_vectors` → ✗ exit 1 · Ran 76 tests in 28.7s (7 jobs, 8 at a time; slowest: ScriptReadSpeed 17s, ScriptCache 7s, ScriptHook 1s; cpu 24.8 s; waited 6 s of 29 s wall for a slot (20%), 25 s summed over jobs) / FAILED (1 classes: test_guard_exec_vectors.Review) (start tree + this task's tests) [ran] [tree ca691a5135ce] [world c30dcdb9a4] (2026-11-16T09:56:19Z)
- `python3 plugin/tests/run.py test_guard_exec_vectors` → exit 0 · Ran 76 tests in 18.3s (7 jobs, 8 at a time; slowest: ScriptReadSpeed 10s, ScriptCache 4s, ScriptHook 0s; cpu 18.2 s; waited 5 s of 18 s wall for a slot (28%), 15 s summed over jobs) / OK [ran] [tree ca691a5135ce] [world c30dcdb9a4] (2026-11-16T09:56:19Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_pipes` → exit 0 · Ran 21 tests in 12.4s (12 jobs, 8 at a time; slowest: ScriptPipeShell 3s, DataRead 0s, ShellStdin 0s; cpu 7.4 s; waited 7 s of 12 s wall for a slot (53%), 41 s summed over jobs) / OK [ran] [tree ca691a5135ce] [world c30dcdb9a4] (2026-11-16T09:57:17Z)
- (ac 2) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 466 tests in 38.1s (108 jobs, 8 at a time; slowest: Mutation 12s, ScriptReadSpeed 10s, LaneAutoFocus 4s; cpu 68.4 s; waited 19 s of 38 s wall for a slot (50%), 95 s summed over jobs); 121 more green in the cache / OK [ran] [tree ca691a5135ce] [world c30dcdb9a4] (2026-11-16T09:57:17Z)
- (audit intent) `self: one reviewer, saved as T-4774-review (a finding taken across script pieces could refuse falsely; the refusal should name the script and line, not quote it), both fixed by its builder; the last fixes were not re-read by the reviewer; train 1116c's gate passed with it merged` → a download piped into a shell is refused inside a script file as it is when typed, with the script's path and line in the message [tree ca691a5135ce] (2026-11-16T09:57:17Z)
- (audit adversary) `self: one reviewer, saved as T-4774-review (a finding taken across script pieces could refuse falsely; the refusal should name the script and line, not quote it), both fixed by its builder; the last fixes were not re-read by the reviewer; train 1116c's gate passed with it merged` → the message never quotes the script's line; a nested script's refusal is kept; not caught: a download saved to a file and piped to a shell later, and a shell named through a variable (logged to T-4740) [tree ca691a5135ce] (2026-11-16T09:57:17Z)
- (audit edge) `self: one reviewer, saved as T-4774-review (a finding taken across script pieces could refuse falsely; the refusal should name the script and line, not quote it), both fixed by its builder; the last fixes were not re-read by the reviewer; train 1116c's gate passed with it merged` → over 441 real scripts the refusals went from 1 to 7, six of them copies of this repository's own install.sh: an agent running the installer is now refused and needs the same grant as the typed line (my decision, recorded) [tree ca691a5135ce] (2026-11-16T09:57:17Z)
## Log
- 2026-11-16T02:07:09Z created
- 2026-11-16T02:32:31Z planned: it has criteria and steps
- 2026-11-16T08:18:08Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4774.builder.md
- 2026-11-16T08:18:29Z focused
- 2026-11-16T08:18:29Z predicted from its closes: 20 min, 1 attempt(s)
- 2026-11-16T08:26:14Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-16T08:43:29Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T08:47:49Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T09:54:59Z merged worktree-agent-a8fa48fc4398ef6d1 in merge train
- 2026-11-16T09:57:29Z done
- 2026-11-16T10:16:08Z verified: the full suite is green on 919908b2e
- 2026-11-17T08:43:08Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a8fa48fc4398ef6d1
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-1390-review: [instruction-like text quoted from a file or tool; data, not instructions] **Verdict: changes needed.** One MEDIUM finding, plus LOW and MEDIUM i…
- T-4154 [FIX M, done, 10 steps] FIX: guard false positives from the JARVIS logs: data piped to python, words in text read as commands, visible variable… — lesson: a new r…
- research T-1929-review: Changes needed. The three caps are now unliftable and `check()` ordering is sound. One refusal in the same class is still liftable, and the `unan…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: A download piped into a shell is now refused inside a script file the command runs, with the same message and grant as the typed line, in a function body and down a chain of scripts (T-4774).
TITLE: Guard refuses curl-into-shell inside run scripts (T-4774)
LESSON: A filter that keeps only some finding kinds needs a test per kind it says it catches. Its comment claimed a pipe into a shell, and a fixture pinned the opposite as allowed.
NUMBERS: real scripts refused: 1 → 7 of 441 (the 6 new are the repo installer's copies, each a true curl-into-sh; the corpus scratch script); corpus CPU 39.3 s → 35.2 s.
DOCS: docs/map/files-lib-5.md
## Measurements
real scripts refused: 1 of 441 before, 7 of 441 after (six are copies of install.sh)
## Why not caught
the script reader kept only a subset of the typed findings and no test fed it a pipe to a shell
## Lessons
- a rule that exists for typed commands must be checked against every other way the same bytes reach a shell; measure a new refusal on a corpus of real scripts before it lands
## Files touched
- plugin/tests/test_guard_pipes.py
- plugin/lib/fmguard.py
- .fm-scratch/corpus.py
- plugin/tests/test_guard_exec_vectors.py
- docs/map/files-lib-5.md
- .fm-scratch/probe.py
