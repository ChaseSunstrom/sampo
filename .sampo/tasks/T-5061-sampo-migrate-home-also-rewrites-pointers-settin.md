---
id: T-5061
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: [T-5060]
source: user
created: 2026-11-19T04:09:01Z
updated: 2026-11-26T01:50:28Z
batched_in: T-6691
---
# sampo migrate home also rewrites pointers: settings hooks, plugin records, systemd units, CLAUDE.md lines, Claude Code project keys, with --undo (slice of T-3854)
## Raw request
> sampo migrate home also rewrites pointers: settings hooks, plugin records, systemd units, CLAUDE.md lines, Claude Code project keys, with --undo (slice of T-3854)
## Interpretation
Slice of T-3854 steps 3: extends plugin/lib/sampo/homemove.py only (new functions; the folder move in migrate() unchanged). Scratch HOME in a temp dir in tests, never this machine. Needs T-5060 landed to resolve the new home at runtime; test with FOREMAN_HOME-style injection until then.
## Assumptions (confidence)
## Acceptance criteria
- [ ] on a scratch HOME the migration rewrites every pointer, links old project-key folders, records each file hash in the manifest, a rerun changes nothing, --undo restores byte for byte; never touches lines naming another project — verify with `nice -n 10 python3 plugin/tests/run.py test_migrate_pointers`
## Non-goals
## Approach (options → choice → why)
Options: (1) extend homemove manifest with per-file rewrites and hashes (chosen 70%, one undo); (2) separate rewrite verb (fails: two manifests); (3) leave pointers to symlinks only (fails: project keys and unit names stay old, memory orphaned). Choice 1.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests on a scratch HOME (temp dir) for each pointer kind and undo  <- CURRENT
2. [ ] extend homemove.py: _rewrite_pointers, _move_project_keys, unit rewrite plus daemon-reload hook (injected in tests), manifest entries
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T04:09:01Z created
- 2026-11-19T04:09:12Z criterion 1 verify: `placeholder` → `nice -n 10 python3 plugin/tests/run.py test_migrate_pointers`
- 2026-11-19T04:11:26Z set depends_on=['T-5060']
- 2026-11-19T04:32:59Z from T-5060's build: core.pin_slug(old_root, new_root) exists and nothing calls it yet; the move must call it, and must rewrite each moved project's meta.json root (find_project's fallback scan at core.py ~3113 matches cwd against meta root). Cargo lane folders hash the lane's real path, so a moved checkout loses its warm cargo target (rebuilds, no data loss)
- 2026-11-19T04:57:20Z from T-5060: core.foreman_home must honour SAMPO_HOME before FOREMAN_HOME (install.sh line 27 already installs there), and the guard's FOREMAN_HOME marks (fmguard ~9365) need the SAMPO_HOME spellings beside them
- 2026-11-26T01:50:28Z batched into T-6691
## Follow-ups captured
