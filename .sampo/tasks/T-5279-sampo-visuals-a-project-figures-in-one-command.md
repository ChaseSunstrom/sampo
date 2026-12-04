---
id: T-5279
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/visuals.py, plugin/lib/sampo/cli.py, plugin/tests/test_visuals.py]
depends_on: [T-5277, T-5278, T-3733, T-4327]
source: user
created: 2026-11-19T06:13:24Z
updated: 2026-11-26T01:51:19Z
parent: T-4330
big_key: make
big_sig: 29b4cfcf
harness_plan: big
batched_in: T-6791
---
# sampo visuals: a project figures in one command
## Raw request
> Child make of T-4330 (Skills for any project): sampo visuals: a project figures in one command
## Interpretation
T-4330's Design, the interfaces this child touches:
- interface: sampo visuals [make|check] [ROOT] [--cmd C | --url U] [--no-shots] [--into README.md] [--force] [--json], in plugin/lib/sampo/visuals.py with its shim plugin/lib/fmvisuals.py; make is the default action, read from one words positional (a first word that is not make or check is ROOT), since two optional positionals would read sampo visuals ROOT as an unknown action
- note: T-4914 (built in its lane, not merged: readme check --prose, about 116 lines in readme.py and 7 in cli.py) touches the draft child files; whichever lands second rebases, no ordering needed
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo visuals ROOT runs readme plan, drafts and draws the diagrams, plans and renders the panels into docs/assets/panels, shoots when --cmd, --url or a found start command allows (a note when not), places the snippets with --into, keeps hand-edited specs and existing screenshots unless --force, ends with visuals.check and exits 1 naming each fault; a second run with nothing changed writes no file — verify with `python3 plugin/tests/run.py test_visuals`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests on two stackrepos fixtures with readme.shots patched to a stub shooter  <- CURRENT
2. [ ] make() in visuals.py: each figure rendered into a temp folder and copied only when its bytes differ, then place() for --into and check()
3. [ ] register sampo visuals in cli.py: one words positional (make or check, else ROOT and make), --cmd, --url, --no-shots, --into, --force and --json
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:24Z created
- 2026-11-19T06:19:57Z set depends_on=['T-5277', 'T-5278', 'T-3733', 'T-4327']
- 2026-11-26T01:51:19Z batched into T-6791
## Follow-ups captured
