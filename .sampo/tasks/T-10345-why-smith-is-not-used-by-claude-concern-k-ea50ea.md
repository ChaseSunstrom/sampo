---
id: T-10345
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-12-03T12:45:43Z
updated: 2026-12-04T00:57:43Z
asked: verbatim
builder: 2026-12-04T00:57:43Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# Why Smith is not used by Claude (concern K-EA50EA)
## Raw request
> Why Smith is not used by Claude (concern K-EA50EA)
## Interpretation
Reading 1 (chosen): the user's concern K-EA50EA (why Smith, the sampo code loop, is not used by Claude) plus their steer 'what about all of the features? like multi machine/organization stuff? and everything?' mean: Sampo ships named product features (Smith, fleet claims across machines, bus, machine identity, repo sync) whose use by Claude Code sessions nobody measures. The outcomes census counts verbs, skills, playbooks, night jobs, hooks and unwired functions, but has no row for a whole feature, so 'exists, but off by default or never reached from Claude Code' is invisible (fleet claims need FOREMAN_CLAIMS_REMOTE and the only claim on record expired 2026-11-06; Smith has no path from a Claude session). Build a feature level in the census: a data table of named features, each with its harnesses, its switch and default, how a Claude Code session reaches it, and the census keys that count as real use; the census prints one verdict per feature (on and used by Claude, on and unused, opt-in and off, not reachable from Claude Code) with the one action that fixes it, and files one capture per gap. Reading 2 (ruled out): answer the Smith question in prose or build a new organization feature. Prose is not checkable and the repo has no organization feature (grep finds none), so the table lists 'organization sharing' only as not built and never invents it; building new multi-machine features is a separate task per gap the census then files.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the feature census has tested rows, a verdict and an action per row — verify with `python3 plugin/tests/run.py test_census_features`
- [ ] the live census prints a feature row for Smith and for fleet claims — verify with `set -o pipefail; sampo outcomes --census | grep -q '^  feature smith' && sampo outcomes --census | grep -q '^  feature fleet'`
- [ ] the existing census and outcomes tests still pass — verify with `python3 plugin/tests/run.py test_census_doctor test_census_night test_outcomes`
## Non-goals
## Approach (options → choice → why)
Option 1: new data file plugin/data/features.json read by a new outcomes.feature_items(p, days) that joins each row with used_counts keys and env/profile switch state, adds kind 'feature' items to census() and its printer, and census_captures files one capture per gap; likely outcome: one place, same gates and same capture path as the rest of the census, about 150 lines. Option 2: use-what-exists: only add rows for Smith and fleet to the existing CENSUS_SEEDS/REACHED notes; likely outcome: a note per verb but still no on/off/default state and no per-harness split, so a feature that is off by default still reads as just never used. Option 3: do-less: document the answer in README; fails if: nothing is measured, so the next feature that ships off by default or unreachable from Claude goes unnoticed again (exists is not used is not effective). Option 4: a new verb sampo features beside the census; fails if: a second report with its own capture path splits the evidence the census already has, and it adds a verb the census itself then flags as never used. Choice 1 (80%): it extends the one census every night job and capture already read, and the data table keeps the feature list reviewable.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write plugin/tests/test_census_features.py first (red): a temp project, a features.json fixture, and tests that a feature off by default reads 'opt-in, off' with its switch named, a feature whose used key fired reads 'used', a feature with no Claude Code reach reads 'not reachable from Claude Code', census_captures files one capture per gap and none twice, and the real plugin/data/features.json parses with every row naming switch, default, harnesses, reach and used keys  <- CURRENT
2. [ ] Add plugin/data/features.json with grounded rows: smith (verb code; reach from Claude Code: lane builders and the planner worker, state which), fleet claims (FOREMAN_CLAIMS_REMOTE, off by default, verb fleet), bus (verb bus), machine identity (verb machine), repo sync (sampo sync on), and one row 'organization sharing' marked not built so the gap is visible; read each switch from the code, not from memory
3. [ ] Add outcomes.feature_items and wire it into census(), the printer order and census_captures; keep the census fast (no new git or network calls; read the switch from env and meta only); run the new and existing census tests and the live census
4. [ ] Document the feature level in the README census paragraph and add a CHANGELOG line; answer the user's question in the task's close note with the census verdicts (Smith, fleet, bus, sync) and the gap captures it filed
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_census_features` → ✗ exit 1 · run.py: no test matches test_census_features [ran] [world c30dcdb9a4] (2026-12-03T19:08:57Z)
- (ac 2) `set -o pipefail; sampo outcomes --census | grep -q '^  feature smith' && sampo outcomes --census | grep -q '^  feature fleet'` → ✗ exit 1 · sampo: running the lane's own plugin at ~/.cache/sampo-scratch-1000/foreman-4a056f/sampo-brief-c6m312vm/wt [ran] [world c30dcdb9a4] (2026-12-03T19:08:57Z)
- (ac 1) `python3 plugin/tests/run.py test_census_features` → ✗ exit 1 · run.py: no test matches test_census_features [ran] [world c30dcdb9a4] (2026-12-04T00:57:19Z)
- (ac 2) `set -o pipefail; sampo outcomes --census | grep -q '^  feature smith' && sampo outcomes --census | grep -q '^  feature fleet'` → ✗ exit 1 · sampo: running the lane's own plugin at ~/.cache/sampo-scratch-1000/foreman-4a056f/sampo-brief-dmhsea3a/wt [ran] [world c30dcdb9a4] (2026-12-04T00:57:19Z)
## Log
- 2026-12-03T12:45:43Z created
- 2026-12-03T19:03:16Z criterion 2 verify: `sampo outcomes --census | grep -E '^  feature (smith|fleet)' | grep -c feature | grep -qx 2` → `set -o pipefail; sampo outcomes --census | grep -q '^  feature smith' && sampo outcomes --census | grep -q '^  feature fleet'`
- 2026-12-04T00:57:43Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10345.builder.md
## Follow-ups captured
