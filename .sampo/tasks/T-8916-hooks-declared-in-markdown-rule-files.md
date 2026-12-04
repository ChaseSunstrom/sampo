---
id: T-8916
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:23Z
updated: 2026-12-03T06:36:32Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
---
# Hooks declared in markdown rule files
## Raw request
> FEATURE: Hooks declared in markdown rule files
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Rival: hookify. plugin/hooks/hooks.json is static. A rule file with a matcher and a message compiles to a hook entry, so a lesson becomes an enforced check without editing JSON.
> DONE-WHEN: a rule file with a matcher and message compiles to a hook that fires on a matching tool call :: python3 plugin/tests/run.py test_hooks -k rule_hooks
## Interpretation
Reading 1 (chosen): a checked-in markdown file .sampo/rules/NAME.md (front matter lines 'on: bash|path', 'pattern: REGEX', 'action: block|warn'; the body is the message) is read by the existing PreToolUse user-rule check in core.rule_hits and behaves exactly like a rule added with sampo rule add, so a lesson becomes an enforced check without editing JSON or the CLI. Reading 2 (ruled out): generate entries into plugin/hooks/hooks.json, because that file is static plugin config under protected core, each entry costs a new hook process per call (speed standing), and the guard hook already runs a regex check on every Bash and edit call. T-0971 already built the regex rule store (rules.json, sampo rule add) and chose no markdown format; this adds only the file source, nothing duplicates T-8904 (session-context team rules).
## Assumptions (confidence)
## Acceptance criteria
- [ ] a rule file in .sampo/rules with on: bash, pattern and action: block denies a matching Bash command with the file's message as the why, a warn file adds the message as a note and the call runs, a path file matches an edited path, and a non-matching call is untouched — verify with `python3 plugin/tests/run.py test_user_rules -k rule_files`
- [ ] a malformed rule file (bad regex, unknown action, no pattern) is skipped with a rule fault note and the other rule files and stored rules still fire — verify with `python3 plugin/tests/run.py test_user_rules -k rule_file_bad`
## Non-goals
## Approach (options → choice → why)
Option 1: core.file_rules(p) scans p.root/.sampo/rules/*.md (max 50 files, 4000 bytes each), hand-parses the front matter, validates like _valid_rules plus the add_rule compile check, returns rule dicts (pattern, on, action, why=body capped at RULE_MAX*2, file=name); core.rule_hits appends them after the stored rules with n=file name, so the time box, the RULE_SCAN fail-closed and the hooks.py block/warn paths all apply unchanged; likely outcome: about 50 lines in core.py, 0 in hooks.py, a bad file is a _rule_fault and skipped. Option 2: use-what-exists: tell users to run sampo rule add; fails if: the rule lives in machine-local state, not the repo, and the DONE-WHEN asks for a rule file. Option 3: do-less: document the format only; fails if: nothing reads the file, so no hook fires. Option 4: compile files into hooks.json entries; fails if: hooks.json is protected core and static, and it adds a hook process per rule on every call. Choice 1 (80%): reuses the guarded, time-boxed matcher with no new hook and no new process on the hot path.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first in plugin/tests/test_user_rules.py (class UserRules, uses self.bash/self.edit and a file written under self.repo/.sampo/rules): add test_rule_files_block_warn_and_path (block denies with the body as why and rc 2, warn is a note and rc 0, path file blocks an Edit, a non-matching call is untouched) and test_rule_file_bad_is_skipped_and_the_rest_hold (bad regex file plus a good file; the good one still blocks; rule fault text names the bad file); both red now  <- CURRENT
2. [ ] In plugin/lib/sampo/core.py near rules()/rule_hits (line ~9182-9300) add file_rules(p): scandir p.root/.sampo/rules for *.md (missing dir returns [] cheaply), cap 50 files and 4000 bytes, parse front matter by hand between the --- lines (key: value), require on in (bash, path), non-empty pattern <= RULE_MAX that compiles, action default warn; body becomes why; bad file calls _rule_fault(name, why) and is skipped
3. [ ] In core.rule_hits build todo from rules(p) plus file_rules(p) (file rules after, n = file name instead of an index); leave rules(), add_rule, drop_rule, sampo rule list/rm untouched so rm N cannot hit a file rule; check hooks.py lines ~5640-5660 and edit.py line 86 print r['pattern'] and n fine for a string n
4. [ ] Run python3 plugin/tests/run.py test_user_rules test_hooks test_guard; add one CHANGELOG.md line and a short paragraph on the file format where sampo rule is documented (grep docs for 'sampo rule'); capture as a follow-up that the guard should protect .sampo/rules from Claude edits (self-authorize) via sampo capture --source discovered
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_user_rules -k rule_files` → ✗ exit 1 · run.py: no test matches test_user_rules with -k rule_files [ran] [world c30dcdb9a4] (2026-12-03T06:36:32Z)
- (ac 2) `python3 plugin/tests/run.py test_user_rules -k rule_file_bad` → ✗ exit 1 · run.py: no test matches test_user_rules with -k rule_file_bad [ran] [world c30dcdb9a4] (2026-12-03T06:36:32Z)
## Log
- 2026-11-30T16:44:23Z created
## Follow-ups captured
