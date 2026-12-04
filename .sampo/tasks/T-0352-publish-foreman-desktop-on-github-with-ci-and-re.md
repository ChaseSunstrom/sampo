---
id: T-0352
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [.github/workflows/test.yml]
depends_on: []
source: user
created: 2026-10-06T04:38:42Z
updated: 2026-11-27T04:06:30Z
builder_model: haiku
plan_verify: [python3 -I -c "import yaml; yaml.safe_load(open('.github/workflows/test.yml'))", python3 -I -c "import yaml; yaml.safe_load(open('.github/workflows/pages.yml'))"]
base: 231040301a5fd6e1ce95175f0901b10742050a8b
base_tree: 746b533cba6a62046dc90cc6597905a6a54cc425
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-27T04:03:31Z
plan0_scope: [.github/workflows/test.yml]
pilot_kind: resolve
pilot_started: 1795752345
resolves: [uncommitted@2026-11-27T04:05:46Z]
paused_tree: 746b533cba6a62046dc90cc6597905a6a54cc425
resolve_causes: [no-commit]
---
# Publish Foreman Desktop on GitHub with CI and release pipelines
## Raw request
> Publish Foreman Desktop on GitHub with CI and release pipelines
## Interpretation
The user said yes to publishing the app on GitHub, with build pipelines. Foreman's repo is public, so this one is too. No gh or token exists here: install gh to ~/.local/bin; the login is the user's.
## Assumptions (confidence)
State 2026-11-17: ~/projects/foreman-desktop exists (0.2.0, the Sampo Desktop rename) with .github/workflows/ci.yml and release.yml and an origin remote, but the GitHub repo answers 404, so it was never created; gh is installed and logged in; port 22 to GitHub times out here, so the push goes over ssh.github.com:443 as Foreman's own repo does (90%). The user's yes to publishing (2026-10-06) still stands (80%).
## Acceptance criteria
- [ ] github.com/ChaseSunstrom/foreman-desktop exists (public, like Foreman) with main pushed — verify with `git -C ~/projects/foreman-desktop ls-remote origin main`
- [ ] CI (type-check, Rust tests) runs on every push and a v* tag builds Linux and macOS bundles into a public release (no Windows: fm decide) — verify with `python3 -c "import json, urllib.request as u; g = lambda p: json.load(u.urlopen('https://api.github.com/repos/ChaseSunstrom/foreman-desktop/' + p)); runs = g('actions/runs?per_page=30')['workflow_runs']; ci = next(r for r in runs if r['name'] == 'CI' and r['status'] == 'completed'); rel = next(r for r in runs if r['name'] == 'Release' and r['head_branch'] == 'v0.1.0'); assets = [a['name'] for a in g('releases/tags/v0.1.0')['assets']]; assert (ci['conclusion'], rel['conclusion']) == ('success', 'success'), (ci['conclusion'], rel['conclusion']); assert any(a.endswith('.AppImage') for a in assets) and any(a.endswith('.dmg') for a in assets), assets; print('ok', assets)"`
## Non-goals
Windows bundles; code signing; an app store listing.
## Approach (options → choice → why)
1) gh repo create the public repo, set the repo's core.sshCommand to the 443 route, push main, then push a v0.2.0 tag so release.yml builds the Linux and macOS bundles (no Windows, per the earlier decision). Likely: a public repo with green CI and a first release. Failure mode: the workflows haven't run on GitHub before, so the first CI or tauri build may go red and need a fix round. 2) Push main only and leave the release for a later tag. Likely: CI proven first at lower risk. Failure mode: the 'release pipeline' half stays unproven. 3) Build bundles locally and upload them with gh release. Likely: a release without CI. Failure mode: no pipeline, which the request asks for. Choice 1 (80%): it does what was asked; a red first run is fixed in the same task.
## Risks and rollback
Outward: a new public repository under the user's account. Rollback: gh repo delete (the user's call) or make it private. Nothing secret is in the tree: check with a scan for keys, hosts and the user's domain before the first push.
Blast radius (sampo graph blast): co-changes plugin/tests/test_macos_portable.py, docs/map/ops-3.md, plugin/lib/sampo/ci.py, plugin/tests/test_ci_matrix.py, plugin/tests/test_ci_shards.py.
## Execution prompt
## Steps
1. [ ] repo hygiene: license, README, ignore list  <- CURRENT
2. [ ] workflows: ci.yml and release.yml (tauri-action)
3. [ ] Scan the tree and history for keys, tokens, host names, addresses and the user's domain (none may go public); set core.sshCommand to the 443 route
4. [ ] gh repo create (public), push main, watch CI; fix a red first run
5. [ ] Push tag v0.2.0, watch release.yml build the Linux and macOS bundles into the release
## Resume here
<!-- auto -->
- 2026-10-08T22:50:15Z step 1/3: repo hygiene: license, README, ignore list
- git: foreman/build; 0 uncommitted
- failures met: json.decoder.jsondecodeerror: expecting value: line 0 column 0 (char 0)
## Docs impact
## Verification evidence
- (step 1) `bash -c 'cd ~/projects/foreman-desktop && test -f LICENSE && grep -q MIT src-tauri/Cargo.toml && bun install --frozen-lockfile'` → exit 0 · $ svelte-kit sync || echo '' / Checked 66 installs across 99 packages (no changes) [373.00ms] [ran] [tree 4848aa4d9c28] (2026-10-06T04:40:12Z)
- (step 2) `bash -c 'cd ~/projects/foreman-desktop && bun x --bun js-yaml .github/workflows/ci.yml >/dev/null && bun x --bun js-yaml .github/workflows/release.yml >/dev/null'` → exit 0 · (no output) [ran] [tree 4848aa4d9c28] (2026-10-06T04:40:20Z)
- (step 1) `cd ~/projects/foreman-desktop && grep -q 'MIT License' LICENSE && grep -q Releases README.md && grep -q node_modules .gitignore` → exit 0 · (no output) [ran] [tree 023d8f3c3f0e] (2026-10-06T20:47:12Z)
- (step 2) `cd ~/projects/foreman-desktop && python3 -c "import re; [print(f, 'unpinned') or exit(1) for f in ('.github/workflows/ci.yml', '.github/workflows/release.yml') for u in re.findall(r'uses: (\S+)', open(f).read()) if not re.search(r'@[0-9a-f]{40}$', u)]"` → exit 0 · (no output) [ran] [tree 023d8f3c3f0e] (2026-10-06T20:47:12Z)
## Log
- 2026-10-06T04:38:42Z created
- 2026-10-06T04:39:01Z focused
- 2026-10-06T04:40:20Z waiting: the user's gh auth login (gh installed to ~/.local/bin/gh v2.102.0, checksum verified)
- 2026-10-06T04:40:20Z paused: focus moved to T-0351
- 2026-10-06T04:47:19Z re-based: what other work changed while it was paused isn't its own change
- 2026-10-06T04:47:19Z focused
- 2026-10-06T04:48:27Z paused: focus moved to T-0326
- 2026-10-06T04:51:28Z blocked: waits for the user's GitHub login: ~/.local/bin/gh auth login -h github.com -p ssh -w (repo, workflows, LICENSE and README are committed locally, ready to push)
- 2026-10-06T20:46:38Z unblocked: the repo exists and main is pushed over ssh (CI green on c9f54f6); gh isn't needed to tag, and runs are readable through the public API
- 2026-10-06T20:46:38Z re-based: what other work changed while it was paused isn't its own change
- 2026-10-06T20:46:38Z focused
- 2026-10-06T20:47:07Z criterion 2 verify: `bash -c 'gh run list -R ChaseSunstrom/foreman-desktop -L 5 --json conclusion,name | grep -q success'` → `python3 -c "import json, urllib.request as u; g = lambda p: json.load(u.urlopen('https://api.github.com/repos/ChaseSunstrom/foreman-desktop/' + p)); runs = g('actions/runs?per_page=30')['workflow_runs']; ci = next(r for r in runs if r['name'] == 'CI' and r['status'] == 'completed'); rel = next(r for r in runs if r['name'] == 'Release' and r['head_branch'] == 'v0.1.0'); assets = [a['name'] for a in g('releases/tags/v0.1.0')['assets']]; assert (ci['conclusion'], rel['conclusion']) == ('success', 'success'), (ci['conclusion'], rel['conclusion']); assert any(a.endswith('.AppImage') for a in assets) and any(a.endswith('.dmg') for a in assets), assets; print('ok', assets)"`
- 2026-10-06T20:47:07Z criterion 2 text: CI (type-check, Rust tests) runs on every push and a v* tag builds Linux, Windows and macOS bundles into a release → CI (type-check, Rust tests) runs on every push and a v* tag builds Linux and macOS bundles into a public release (no Windows: fm decide)
- 2026-10-08T22:55:18Z paused: focus moved to T-0364
- 2026-10-08T23:50:48Z blocked: step 3 needs a GitHub repo created: gh isn't logged in on this machine (git over SSH works, the API doesn't); needs the user's gh auth login
- 2026-11-06T19:13:43Z unblocked
- 2026-11-06T19:13:44Z unblocked: github.com/ChaseSunstrom/foreman-desktop exists (git ls-remote: main at abe2a2cce), so step 3's repo is made; the rest goes over git ssh
- 2026-11-17T04:49:31Z step 3 text: create the repo, push, tag v0.1.0, watch the runs → Scan the tree and history for keys, tokens, host names, addresses and the user's domain (none may go public); set core.sshCommand to the 443 route
- 2026-11-18T03:10:09Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-0352.builder.md
- 2026-11-27T04:03:23Z planning pass: scope .github/workflows/test.yml
- 2026-11-27T04:03:25Z lane: ~/.claude/foreman.lanes/T-0352 on foreman/T-0352
- 2026-11-27T04:03:31Z focused
- 2026-11-27T04:03:31Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-27T04:03:39Z focused
- 2026-11-27T04:06:19Z blocked: Publish steps need ~/projects/foreman-desktop (repo create, push main, tags, CI and release watch), but the Ward confine guard blocks every write and cd there from this lane, so I stopped rather than work around it. Verified: type-check 0 errors (327 files), bun run build ok, cargo test 10 passed (log .fm-scratch/cargo-test.log), all five pinned action SHAs resolve on GitHub, SSH to github.com over 443 authenticates. Changed in foreman-desktop before the block: core.sshCommand set to the 443 route, branch t-0352-publish created then deleted (no commits). Not done: fixture chase@ -> user@ in src-tauri/src/lib.rs:505 (blocked Edit; cosmetic, fake host). Decision needed: publish v0.2.0 only (v0.1.0 is pre-rename Foreman Desktop; AC2 names v0.1.0). Author email 09elude7985.wildland928@passmail.com is already in the public Sampo history.
- 2026-11-27T04:06:30Z lane removed: ~/.claude/foreman.lanes/T-0352
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-0326 [FEATURE M, blocked, 1 steps] Publish Foreman Desktop and add install.sh --desktop
- decision 2026-10-06: The desktop app lives in its own repo (~/projects/foreman-desktop), not apps/desktop in the Foreman checkout
- T-0351 [FEATURE M, planned, 3 steps] Desktop UI cleanup: conversations without tool-call spam, and a tidier UI
- playbook Release and changelog (skills/playbooks/references/release/release-and-changelog.md)
## Preflight
Changed in scope since this was planned (2026-10-06): .github/workflows/test.yml; re-ground the plan against them before editing
