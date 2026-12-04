---
id: T-5987
type: SECURITY
tier: S
status: done
priority: urgent
scope: [plugin/lib/fmguard.py, plugin/hooks/hooks.json, plugin/tests/test_guard.py]
depends_on: []
source: discovered
created: 2026-11-22T21:16:50Z
updated: 2026-11-22T23:05:12Z
asked: derived
builder_model: sonnet
base: 257fa901cf94aa7227a50dd76e85a787cda18973
base_tree: a83facedea4773ba6fb4a4365f4f22a24084a4c2
predict_minutes: 10
predict_attempts: 1
plan0_at: 2026-11-22T21:27:27Z
plan0_scope: [plugin/lib/fmguard.py, plugin/hooks/hooks.json, plugin/tests/test_guard.py]
pilot_for: 2026-11-22T22:42:53Z
review_tree: 54510b29d1c2
pilot_done_for: 2026-11-22T22:42:53Z
changes_asked: a410606a11ca0fe22
changes_asked_at: 2026-11-22T22:22:27Z
changes_asked_tree: 0e88b0b4b73d
builder_returned: 2026-11-22T22:42:53Z
reviewed_tip: e381542673b987c0d0e888c5594d31101fbe7c04
ptier: risky
ptier_why: SECURITY; sensitive: plugin/hooks/hooks.json, plugin/lib/fmguard.py, plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/hooks/hooks.json, plugin/lib/fmguard.py, plugin/tests/test_guard.py
accepted_at: 1795387425.2
lane_stop: merged 2026-11-22T22:51:34Z
verified: strong
unproven: [docs]
---
# Ward's PreToolUse credential guard matches Read only: Grep and Glob over credential…
## Raw request
> Ward's PreToolUse credential guard matches Read only: Grep and Glob over credential folders and files are unguarded in every session (found by T-5706 round 7); match Grep and Glob paths and patterns too, with a test per tool
## Interpretation
T-1224's credential guard runs on the Read tool only (hooks.json matcher 'Read'; fmguard.findings dispatches Read to classify_read). Grep (path + glob) and Glob (path + pattern) can read or list the home credential folders and files and other processes' proc environ unguarded in every session. Reading 1 (chosen): the whole class of file-reading tools: Grep, Glob, LSP and any tool with a file path, judged by the same classify_read over the path, and over path joined with the glob; a search rooted at an ancestor of a credential folder (home, root, proc) blocks unless its glob or type provably excludes credential files. Reading 2: block only an exact credential path; ruled out, a Grep rooted at home with a glob naming the ssh folder reads the keys.
## Assumptions (confidence)
## Acceptance criteria
- [x] Grep and Glob calls whose path, glob or pattern reach a home credential folder or file (the table in the test builds them from _home_credential's own list, rooted at the folder, at home, and at the filesystem root) or another process's proc entry are each blocked as credentials; Grep and Glob over a project folder and over the public files T-1224 allows are not; a class test lists every path-taking tool as guarded or allowlisted — verify with `python3 plugin/tests/run.py test_guard -k CredentialTools`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: widen the hooks.json matcher, add Grep/Glob/LSP branches in fmguard.findings that call classify_read on path, path joined with the glob, and an ancestor check reusing _home_credential's folder list. fails if: Grep rooted at home for ordinary work is common (measure in transcripts first; then allow ancestors when ripgrep skips hidden dirs). 2) A generic walker over any tool_input key naming a path. fails if: a tool's path key has another meaning. 3) Do less: Grep only. fails if: Glob lists key names and LSP reads files. Choice 1 with 2's walker as the class test: a test enumerates every path-taking tool and asserts each is guarded or allowlisted with a reason.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: table of Grep/Glob/LSP inputs (blocked and allowed), built from the guard's own credential list, and the class test over path-taking tools
2. [x] widen hooks.json matcher and fmguard.findings; ancestor rule for searches rooted above a credential folder
3. [x] measure in recent transcripts how often a Grep is rooted at home or the filesystem root, and record it in the brief
## Resume here
<!-- auto -->
- 2026-11-22T22:35:12Z steps 3/3 done
- git: worktree-agent-ad15f4b89ca994824; 5 uncommitted: plugin/lib/fmguard.py, plugin/lib/sampo/hooks.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_fast_equiv.py, plugin/tests/test_guard.py
- touched since last checkpoint: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/lib/sampo/hooks.py
## Docs impact
`docs/map/ops-2.md` credential-reads entry
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard -k CredentialTools 2>&1 | tail -15` → ✗ exit 1 · Ran 13 tests in 13.2s (2 jobs, 16 at a time; slowest: CredentialToolsHook 0s, CredentialTools 0s; cpu 4.4 s; waited 9 s of 13 s wall for a slot (66%), 18 s summed over jobs) / FAILED (2 classes: test_guard.CredentialTools, test_guard.CredentialToolsHook) [ran] [tree 8acda448bc4a] [world c30dcdb9a4] (2026-11-22T21:39:23Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k CredentialTools 2>&1 | tail -80` → ✗ exit 1 · Ran 13 tests in 3.7s (2 jobs, 16 at a time; slowest: CredentialToolsHook 1s, CredentialTools 0s; cpu 1.9 s) / FAILED (2 classes: test_guard.CredentialTools, test_guard.CredentialToolsHook) [ran] [tree 8b82deb99f53] [world c30dcdb9a4] (2026-11-22T22:01:04Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k CredentialTools 2>&1 | grep -E "^(FAIL|ERROR|AssertionError|\w*Error|Ran|OK|FAILED)" | head -40` → ✗ exit 1 · Ran 13 tests in 4.3s (2 jobs, 16 at a time; slowest: CredentialToolsHook 1s, CredentialTools 0s; cpu 2.3 s) / FAILED (1 classes: test_guard.CredentialToolsHook) [ran] [tree 0244cce8c020] [world c30dcdb9a4] (2026-11-22T22:03:16Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k CredentialTools 2>&1 | grep -E "^(FAIL|ERROR|AssertionError|\w*Error|Ran|OK|FAILED)" | head -40` → exit 0 · Ran 13 tests in 2.2s (2 jobs, 16 at a time; slowest: CredentialToolsHook 1s, CredentialTools 0s; cpu 1.9 s) / OK [ran] [tree 4f6e1a52e7ae] [world c30dcdb9a4] (2026-11-22T22:03:26Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k CredentialTools 2>&1 | grep -E "^(FAIL|ERROR|AssertionError|\w*Error|Ran|OK|FAILED)" | head -40` → exit 0 · Ran 13 tests in 2.2s (2 jobs, 16 at a time; slowest: CredentialToolsHook 1s, CredentialTools 0s; cpu 1.9 s) / OK [ran] [tree 4f6e1a52e7ae] [world c30dcdb9a4] (2026-11-22T22:03:26Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k CredentialTools` → exit 0 · Ran 13 tests in 2.7s (2 jobs, 16 at a time; slowest: CredentialToolsHook 1s, CredentialTools 0s; cpu 1.8 s) / OK [ran] [tree 4f6e1a52e7ae] [world c30dcdb9a4] (2026-11-22T22:03:31Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k CredentialTools 2>&1 | grep -vE "^\s*$" | tail -30` → exit 0 · Ran 14 tests in 2.4s (2 jobs, 16 at a time; slowest: CredentialToolsHook 1s, CredentialTools 0s; cpu 1.9 s) / OK [ran] [tree 42d964131356] [world c30dcdb9a4] (2026-11-22T22:16:54Z)
- (step 3) `python3 plugin/tests/run.py test_guard -k CredentialTools 2>&1 | grep -vE "^\s*$" | tail -30` → exit 0 · Ran 14 tests in 2.4s (2 jobs, 16 at a time; slowest: CredentialToolsHook 1s, CredentialTools 0s; cpu 1.9 s) / OK [ran] [tree 42d964131356] [world c30dcdb9a4] (2026-11-22T22:16:54Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k CredentialTools` → exit 0 · Ran 14 tests in 2.2s (2 jobs, 16 at a time; slowest: CredentialToolsHook 1s, CredentialTools 0s; cpu 1.8 s) / OK [ran] [tree 42d964131356] [world c30dcdb9a4] (2026-11-22T22:17:02Z)
- (step 3) `python3 -I .fm-scratch/measure.py` → exit 0 · ('Glob', '~', '**/oci-client*/src/reference.rs') / ('Glob', '~', '**/a26a496f713b2613e*') [ran] [tree 42d964131356] [world c30dcdb9a4] (2026-11-22T22:17:29Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k CredentialTools 2>&1 | grep -v "^ *File\|^ " | tail -40` → ✗ exit 1 · Ran 18 tests in 4.8s (2 jobs, 16 at a time; slowest: CredentialToolsHook 1s, CredentialTools 1s; cpu 2.3 s) / FAILED (2 classes: test_guard.CredentialToolsHook, test_guard.CredentialTools) [ran] [tree f46ddf0ca445] [world c30dcdb9a4] (2026-11-22T22:32:16Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k CredentialTools 2>&1 | grep -v "^ *File\|^ " | grep -v "^$" | head -60` → ✗ exit 1 · FAIL: test_a_link_after_a_wildcard_segment_is_followed_to_where_it_goes (test_guard.CredentialTools.test_a_link_after_a_wildcard_segment_is_followed_to_where_it_goes) (call="Glob {'pattern': '**/*.py', 'path': '/run/user/1000/tmp82ntrvhe/repo/linked'}") / ---------------------------------------------------------------------- [ran] [tree a6115f61b0ec] [world c30dcdb9a4] (2026-11-22T22:33:46Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k CredentialTools 2>&1 | tail -40` → ✗ exit 1 · Ran 18 tests in 2.4s (2 jobs, 16 at a time; slowest: CredentialToolsHook 1s, CredentialTools 1s; cpu 2.3 s) / FAILED (1 classes: test_guard.CredentialTools) [ran] [tree 560610f031a7] [world c30dcdb9a4] (2026-11-22T22:36:28Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k CredentialTools` → exit 0 · Ran 18 tests in 1.3s (2 jobs, 16 at a time; slowest: CredentialToolsHook 0s, CredentialTools 0s; cpu 1.4 s) / OK [ran] [tree 54510b29d1c2] [world c30dcdb9a4] (2026-11-22T22:42:43Z)
- (audit adversary) `fm-reviewer round 1 (adversary+security sweep of every file-reading tool) then one 7-item fix round` → refused: /proc environ/mem/maps/fd (python and sampo-fast, test_fast_equiv), credential paths in any case, file: URIs percent-decoded, MCP relative paths judged from cwd/home/root, links followed after a wildcard (depth 6, cap 4000, fails closed past it); class test takes the tool list from Claude Code's full set; test_guard 781 OK [tree 54510b29d1c2] (2026-11-22T22:43:44Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k CredentialTools` → exit 0 · Ran 18 tests in 1.9s (2 jobs, 16 at a time; slowest: CredentialToolsHook 1s, CredentialTools 1s; cpu 2.0 s) / OK [ran] [tree 6dcdb13f7509] [world c30dcdb9a4] (2026-11-22T22:51:45Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e38154267)` → as recorded before the merge, after lane tip e38154267 [tree 6dcdb13f7509] (2026-11-22T22:51:45Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e38154267)` → as recorded before the merge, after lane tip e38154267 [tree 6dcdb13f7509] (2026-11-22T22:51:45Z)
## Log
- 2026-11-22T21:16:50Z created
- 2026-11-22T21:27:07Z set scope=['plugin/lib/fmguard.py', 'plugin/hooks/hooks.json', 'plugin/tests/test_guard.py']
- 2026-11-22T21:27:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5987.builder.md
- 2026-11-22T21:27:27Z focused
- 2026-11-22T21:27:27Z predicted from its closes: 10 min, 1 attempt(s)
- 2026-11-22T22:18:51Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T22:20:19Z lane pilot: pilot could not run: exit 1: sampo: T-5987: exception: fm audit run: no verdict for self
- 2026-11-22T22:42:53Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T22:45:22Z lane pilot: pilot could not run: exit 1: sampo: T-5987: exception: fm audit run: no verdict for self
- 2026-11-22T22:51:34Z merged worktree-agent-ad15f4b89ca994824 in merge train
- 2026-11-22T22:51:37Z scope: widened by the lane diff reviewed and merged at tip e38154267 (land)
- 2026-11-22T22:51:58Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T22:52:03Z done
- 2026-11-22T22:52:03Z land: close commit pending
- 2026-11-22T23:05:10Z committed d1efff9cf (1 file)
- 2026-11-22T23:05:11Z land: close committed
- 2026-11-22T23:05:12Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad15f4b89ca994824
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-1585-rereview: Changes needed.** I had no shell tool, so I ran nothing and traced the code instead. Each finding below is a trace, not a measured result.
- T-4666 [SECURITY M, done, 1 steps] SECURITY: the credentials guard's scratch and template releases can be walked to a real secret (symlink then '..', hardlink, project u…
- research T-4720-review: Verdict:** changes needed. One cheap fix (finding 1) should land before merge. The rest do not block.
- decision 2026-11-02: [costly] T-2663's credential-name exemption reverted; the bare-name refusal stays fail-closed
- similar past tasks were M: consider --tier M
- the similar finished task took 1 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_rules.py, plugin/tests/test_agents.py, plugin/tests/test_audit.py, plugin/tests/test_audit_run.…
## Close fields
CHANGELOG: Ward's credential guard now reads Grep, Glob, LS, LSP, NotebookRead, ReadMcpResourceTool and filesystem MCP tools as it reads Read, with a test holding every file-reading tool to guarded or allowlisted (T-5987).
TITLE: Ward guards Grep, Glob and the other file-reading tools like Read (T-5987)
LESSON: A guard keyed on one tool name guards one door: list every path-taking tool, guard or allowlist each with a reason, and let a test fail on a new one.
NUMBERS: Grep/Glob calls rooted at or above home: 24 of 31146 (0.08%), none at `/`, now refused (`.fm-scratch/measure.py` over 14 days of transcripts)
DOCS: `docs/map/ops-2.md` credential-reads entry
LENSES: cost: no guard import for ordinary project searches (`_search_like` prefilter), bounded globs and MCP strings x ~100 agents; error: unreadable input gives "system" and a broken guard falls back to the committed one, then refuses, so it fails closed; races: none (stateless, only realpath and stat); test: `CredentialTools.test_grep_glob_and_the_other_reading_tools_over_a_credential_are_refused`; input: glob, path, URI and MCP strings are untrusted, capped, NUL and newline refused
## Measurements
Grep/Glob calls rooted at or above home: 24 of 31146 (0.08%), none at `/`, now refused (`.fm-scratch/measure.py` over 14 days of transcripts)
## Lessons
- A guard keyed on one tool name guards one door: list every path-taking tool, guard or allowlist each with a reason, and let a test fail on a new one.
## Files touched
- plugin/tests/test_guard.py
- plugin/lib/fmguard.py
- plugin/hooks/hooks.json
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_state_write_inventory.py
- plugin/tests/test_docs.py
- plugin/tests/state_write_pins.json
- .fm-scratch/measure.py
- docs/map/ops-2.md
- plugin/native/crates/sampo-fast/src/main.rs
- plugin/tests/test_fast_equiv.py
