---
id: T-3854
type: FEATURE
tier: L
status: blocked
priority: normal
scope: []
depends_on: [T-5059, T-5060, T-5061]
source: user
created: 2026-11-08T05:56:13Z
updated: 2026-12-03T12:47:40Z
base_note: Calibration: this plan states Choice 70% where FEATURE L closes (96) held on the first finish 94% of the time: 24 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
batched_in: T-6691
---
# Sampo's folders drop the Foreman name: mods/foreman-ui becomes mods/sampo-ui, plugin/rules/foreman.md sampo.md, the home ~/.claude/foreman ~/.claude/sampo and ~/.claude/foreman.lanes ~/.claude/sampo.lanes, with one migration (sampo migrate home) that moves an install, rewrites what points at it (Claude Code settings and plugin records, systemd units, CLAUDE.md lines, Claude Code's per-project folders and memories keyed by the old path) and leaves a symlink at each old path so nothing a user has breaks
## Raw request
> Sampo's folders drop the Foreman name: mods/foreman-ui becomes mods/sampo-ui, plugin/rules/foreman.md sampo.md, the home ~/.claude/foreman ~/.claude/sampo and ~/.claude/foreman.lanes ~/.claude/sampo.lanes, with one migration (sampo migrate home) that moves an install, rewrites what points at it (Claude Code settings and plugin records, systemd units, CLAUDE.md lines, Claude Code's per-project folders and memories keyed by the old path) and leaves a symlink at each old path so nothing a user has breaks
## Interpretation
Reading 1 (chosen): rename the three repo/home names (mods/foreman-ui, rules/foreman.md [T-5048 builds it], home + .lanes) and extend the EXISTING sampo migrate (plugin/lib/sampo/homemove.py, T-2746: renames home/.draft/.evolve/.lanes, leaves symlinks, manifest + backup + --undo, tested in test_migrate.py) so it also rewrites pointers. Reading 2 (ruled out): a brand-new `migrate home` verb written from scratch; homemove already does the move, hashing, resume and undo, and `migrate plugins` (plugins.py) already swaps plugin ids, so duplicating either would fork two undo manifests. Inventory (grep, repo only): foreman-ui 60 files (tests 81 hits, lib 49, mods 15, docs/map 14, MASTER 5, skills 3, install.sh 3, site 3); rules/foreman.md 39 files (tests 44, lib 13, MASTER 6, docs/map 6, site/genesis 4); .claude/foreman 65 files (evals 70, tests 23, site/genesis 12, lib 10, skills 5, templates 4, commands 3, install.sh 3, plugin/settings.json hook command); foreman.lanes 4 files (5 test hits, 1 fmguard comment). Outside the repo: ~/.claude/foreman{,.draft,.evolve,.lanes,.backups}; settings.json hook commands and plugin records (installed_plugins.json ids @foreman/@sampo, marketplace dir); systemd units foreman-night-SLUG / foreman-tick-SLUG (night.py:199, doctor.py:886, foresight.py:227); CLAUDE.md block pointing at ~/.claude/foreman/MASTER.md and rules/foreman.md; ~/.claude/projects/-home-~--claude-foreman* keys (cost.py:34 reads them; lanes, draft, evolve, worktrees all have keys). State slug: core.slug_for(root) = basename + sha1(root)[:6], so Sampo own project slug CHANGES when the checkout path changes (tasks, state, units, cargo-lanes all keyed by it): needs an alias slug map or a pinned slug. core.foreman_home() (core.py:270) hardcodes .claude/foreman and reads FOREMAN_HOME; settings.py:48 _MOD_JSON hardcodes mods/foreman-ui; test_rename_scan SURFACES lists mods/foreman-ui/**.
## Assumptions (confidence)
## Acceptance criteria
- [ ] after sampo migrate home on a scratch install, every hook, unit, marketplace entry and memory folder points at the new paths, the old paths are symlinks, and a session, a lane and a merge train all work; --undo restores it — verify with `nice -n 10 python3 plugin/tests/run.py test_migrate -k home`
- [ ] no repo path a user sees says foreman (mods/, plugin/rules/, docs links); the rename scan's baseline goes down, never up — verify with `nice -n 10 python3 plugin/tests/run.py test_rename_scan`
- [ ] run on this machine at a quiet moment (no merge run), with every live session told to restart — verify with `true`
## Non-goals
## Approach (options → choice → why)
A complete version has: repo renames with readers taking both names; core home helper resolving sampo first then foreman; migrate extended with settings/plugin-record/unit/CLAUDE.md/project-key rewrites each recorded in the manifest for --undo; slug continuity; scratch-HOME tests; this-machine run at a quiet moment. Approaches: (1) rename in repo, readers prefer new path else old, and migrate only moves folders + symlinks (homemove as is): outcome works for paths via symlink, fails if Claude Code keys memory by the new cwd (memories orphaned) and slug changes. (2) Rename + migrate rewrites every pointer and project key (move ~/.claude/projects/-..-foreman* to -..-sampo* with a symlink) plus a pinned slug map: complete, fails if a live session writes during the move. (3) Keep the on-disk home name and only rename repo dirs: cheap, fails the AC (home and lanes must be sampo). (4) Fresh `migrate home` separate from homemove: fails by two manifests/undos. Choice 2 (70%): only it meets every AC; the slug is pinned by a slug alias file so tasks keep their state; the repo renames (slice A) land first, the migrate (B, C) after.
## Risks and rollback
Mid-move breakage: live sessions hold hook commands with the old absolute path (fine via the symlink, but any new cwd resolves to a new slug: pin it); running lanes and trains: worktree .git files and gitdir pointers hold ~/.claude/foreman.lanes paths (symlink keeps them valid; never move during a train: trunk frozen); Claude Code project memory is keyed by the cwd path string so a session started at the new path sees an empty memory unless the -..-foreman key folder is linked/moved; the kith session lives in its own project and shares only ~/.claude (CLAUDE.md, settings.json): the rewrites must edit only lines naming Sampo, never kith keys or files; systemd units hardcode paths and slug in ExecStart and names: rewrite then daemon-reload, stop timers during the move. Rollback: the existing manifest + tar backup + --undo, extended to record each rewritten file hash; undo after drift keeps the new copy and warns (already the homemove behavior). Tests only on a scratch HOME in a temp dir; step 4 on this machine needs a quiet machine (no train, no lanes).
## Execution prompt
## Steps
1. [ ] inventory every path that names foreman (repo dirs, home, lanes, state slug, CC project keys, units, settings, CLAUDE.md, docs) and what reads each  <- CURRENT
2. [ ] in-repo renames with aliases (mods/sampo-ui, rules/sampo.md), tests and docs
3. [ ] sampo migrate home with backups, symlinks and --undo, tested on a scratch install
4. [ ] run it here when no land runs; restart the services; tell live sessions
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-08T05:56:13Z created
- 2026-11-19T04:08:51Z step 1 inventory: done, recorded in Interpretation (repo 60/39/65/4 files per name; home, settings, units, CLAUDE.md, project keys, slug). homemove.py already exists. Step 4 (run here) stays with T-3854, needs a quiet machine: no train, no lanes.
- 2026-11-19T04:09:14Z slice: T-5059
- 2026-11-19T04:09:14Z slice: T-5060
- 2026-11-19T04:09:15Z slice: T-5061
- 2026-11-19T04:09:37Z plan checked (homemove.py exists with backups/symlinks/--undo; slug_for hashes the root path, so the slug pin in T-5060 is load-bearing); still unowned: a text sweep of path strings in plugin/evals (70) and site/genesis (12) once T-5060 lands; T-5061 builds after T-5060
- 2026-11-19T05:28:24Z set depends_on=['T-5059', 'T-5060', 'T-5061']
- 2026-11-19T05:28:25Z plan: steps 2-3 are built by its slices (T-5059 repo renames, accepted; T-5060 home rule and slug pin, accepted; T-5061 migrate home after T-5060); it waits on them, then its step 4 (run here at a quiet moment) and the text sweep of evals/site paths
- 2026-11-26T01:50:28Z batched into T-6691
- 2026-12-03T12:47:40Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
