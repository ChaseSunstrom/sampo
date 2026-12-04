---
id: T-8904
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:22Z
updated: 2026-12-03T06:31:28Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
rival_at: 2026-12-03T06:20:07Z
rival_split: true
builder: 2026-12-03T06:31:28Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Shared team rules checked in the repo
## Raw request
> FEATURE: Shared team rules checked in the repo
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Rival: Cursor team rules and Windsurf shared rules. Sampo's profile is machine-local. A repo file of rules (same shape as the user's rules) applies to every member's sessions, below the user's own words in precedence. @plugin/lib/sampo/profile.py
> DONE-WHEN: a rule in the repo's rule file reaches a fresh session's context and the user's own rule wins a conflict :: python3 plugin/tests/run.py test_profile -k team_rules
## Interpretation
Reading 1 (chosen): a checked-in repo file .sampo/team-rules.md (one '- Topic: rule' line per rule, same shape as the profile items) is read at SessionStart by profile.team_note(root) and added to the session context under a header saying the user's own words and machine profile win a conflict; a team rule whose topic (the words before the first ': ') matches a profile item's headline is dropped. Reading 2 (ruled out): a new rules store with its own CLI and sync; too big for M and the file already travels with git. Reading 3 (ruled out): put team rules inside the machine profile; the profile is machine-local and scrubbed, so it would never reach other members.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a rule in the repo's .sampo/team-rules.md appears in a fresh SessionStart context, within its byte cap, with or without a machine profile — verify with `python3 plugin/tests/run.py test_profile -k team_rules`
- [ ] a team rule whose topic matches a profile item's headline is dropped from the context while the profile item stays (the user's own rule wins), and no subagent context carries the team rules — verify with `python3 plugin/tests/run.py test_profile -k team_rules_user_wins`
## Non-goals
## Approach (options → choice → why)
Option 1: profile.team_note(root) + one call in hooks._profile_note, cap TEAM_MAX bytes, conflict by topic match against profile.items(); likely outcome: small (2 files), reaches every session, subagents skip it so they pay nothing. Option 2: use-what-exists: write the rules into the repo CLAUDE.md or plugin/rules/sampo.md, which Claude Code already loads; likely outcome: reaches Claude Code but not Sampo headless/code runs, and nothing orders it below the user's profile. Option 3: do-less: only document the .sampo/team-rules.md convention; fails if: nothing injects the file, so the DONE-WHEN is not met. Option 4: merge team items into profile.digest(); fails if: the digest is byte-capped at 600 and the profile's leak/withheld gates would drop team rules with a bad private-term list, and test_context_tax budgets break. Choice 1 (80%): smallest change that injects the file and encodes precedence; keeps the user's profile path untouched.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first in plugin/tests/test_profile.py: class Profile gets test_team_rules_reach_a_fresh_session (write .sampo/team-rules.md in the test project, run self.hook('SessionStart') both with self.built() and without a profile, assert the rule and the header are in the context and len within profile.TEAM_MAX) and test_team_rules_user_wins_a_conflict (a rule sharing a topic with a built() profile item is absent, a second rule is present, SubagentStart context has neither); run it red.  <- CURRENT
2. [ ] In plugin/lib/sampo/profile.py add TEAM_MAX (about 500 bytes), TEAM_FILE='.sampo/team-rules.md' and team_note(root): read the file (failure or missing gives ''), keep '- ' lines, drop those whose topic equals an items() headline (case-insensitive), pack whole lines within TEAM_MAX, prefix a header naming the file and the precedence; return ''. Scan with leaks(text) like digest() and return '' on a hit.
3. [ ] In plugin/lib/sampo/hooks.py _profile_note take root=None (not short): append profile.team_note(root) after the digest, and still return it when the profile is missing; pass p.root at the project call site (line ~1312); leave SubagentStart and the short form untouched.
4. [ ] Run python3 plugin/tests/run.py test_profile, test_context_tax and test_smoke_profiles; fix budget overruns by lowering TEAM_MAX, not the tests; document the file in plugin/rules or docs where the profile is documented (one paragraph).
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_profile -k team_rules` → ✗ exit 1 · run.py: no test matches test_profile with -k team_rules [ran] [world c30dcdb9a4] (2026-12-03T06:30:57Z)
- (ac 2) `python3 plugin/tests/run.py test_profile -k team_rules_user_wins` → ✗ exit 1 · run.py: no test matches test_profile with -k team_rules_user_wins [ran] [world c30dcdb9a4] (2026-12-03T06:30:57Z)
## Log
- 2026-11-30T16:44:22Z created
- 2026-12-03T06:31:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8904.builder.md
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- `plugin/lib/sampo/profile.py` is the integration point: add a repo-local team-rules layer, not a committed copy of the machine-local user profile.
- The team-rules file is repo-owned, likely `.sampo/rules.md` or another file under `.sampo/`, and is loaded only for sessions running inside that repository.
- “Same shape as the user’s rules” means the file can reuse the existing user-rule text rendering path in `plugin/lib/sampo/profile.py`, without inventing a new rule schema.
- Precedence is a context behavior: the repo rule must reach the fresh session, but the user’s own machine-local rule must override it on conflict.
Approaches:
- Profile-owned single-file approach: add `Profile.load_team_rules()` or `Profile.team_rules` to `plugin/lib/sampo/profile.py` to read `.sampo/rules.md` from the git root and render it in `Profile.context()`.
- Session-owned injection approach: leave `plugin/lib/sampo/profile.py` user-only and add a repo-rules reader in `plugin/lib/sampo/core.py` or `plugin/lib/sampo/hooks.py` that inserts a “Team rules” block into the fresh session’s prompt after repo discovery.
- Directory-based approach: support `.sampo/rules/*.md` instead of only `.sampo/rules.md`, concatenate files in lexical order into one team-rules block, and still keep that block below the user-rule block.
- Explicit-priority approach: make precedence a rendered behavior in `Profile.context()`, such as emitting “User rules override team rules” or ordering user rules above team rules, so the conflict rule does not depend only on prompt order.
Failure modes:
- If repo-root discovery uses only the current working directory, a fresh session started in a subdirectory will miss `.sampo/rules.md`; `Profile.load_team_rules()` or the `core.py`/`hooks.py` loader must resolve the git root or search upward for `.git`.
- If the team block is rendered after the user block, or rendered without an explicit override note, the conflicting user rule may lose; `Profile.context()` must order or label user rules as higher priority.
- If session context is built before the repo path is known, the fresh session will receive only the machine-local profile; the team-rules loader must run after repo discovery, not only at plugin import time.
- If the test is not named to match `-k team_rules` in `plugin/tests/test_profile.py`, `python3 plugin/tests/run.py test_profile -k team_rules` will not select it; use `test_team_rules` or a test name containing that keyword.
## Dissent
- [x] rival reading: The team-rules file is repo-owned, likely `.sampo/rules.md` or another file under `.sampo/`, and is loaded only for sessions running inside that repository. — answered: rejected: the file name is a free choice; .sampo/team-rules.md is explicit that it is for the team and loads only inside that repo through root, same as the rival reading
- [x] rival approach: Session-owned injection approach: leave `plugin/lib/sampo/profile.py` user-only and add a repo-rules reader in `plugin/lib/sampo/core.py` or `plugin/lib/sampo/hooks.py` that inserts a “Team rules” block into the fresh session’s prompt after repo discovery. — answered: rejected: the reader is a helper in profile.py (where the task points and the profile's leak gate and items live) called from hooks._profile_note; a core.py reader would duplicate the gate
- [x] rival approach: Directory-based approach: support `.sampo/rules/*.md` instead of only `.sampo/rules.md`, concatenate files in lexical order into one team-rules block, and still keep that block below the user-rule block. — answered: rejected: one file is enough for a first cut and keeps the byte cap simple; a directory can be added later without changing the injected block
- [x] rival approach: Explicit-priority approach: make precedence a rendered behavior in `Profile.context()`, such as emitting “User rules override team rules” or ordering user rules above team rules, so the conflict rule does not depend only on prompt order. — answered: adopted: the block header states the user's own words and profile win a conflict, the block comes after the user digest, and a topic clash drops the team rule; the test asserts all three
